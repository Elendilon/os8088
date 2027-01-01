"""Every state of the table at the game's size, 320 x 640, kept: moods x steps of the turn, lamps off and on, and two strokes of light inside."""
import sys, os, numpy as np
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from multiprocessing import Pool
MOODS = ('dusk', 'night', 'green', 'day')
def small(a): return a.reshape(640 * 18 // 18, -1, 960, 3) if 0 else a
def down(a):
    from PIL import Image
    return np.stack([np.asarray(Image.fromarray(a[..., k].astype(np.float32)).resize((320, 640), Image.BOX)) for k in range(3)], -1)
def job(q):
    os.environ['NUMBA_NUM_THREADS'] = '1'
    import comp, scene
    m, f, what = q
    fr = scene.load(f)
    kw = dict(off=dict(lamps=False), on=dict(lamps=True), A=dict(lamps=False, glow=1.0, flash=0.16), B=dict(lamps=False, glow2=0.75, flash=0.12),
              W=dict(lamps=False, rain=1.0), WA=dict(lamps=False, rain=1.0, glow=1.0, flash=0.16), WB=dict(lamps=False, rain=1.0, glow2=0.75, flash=0.12))[what]
    a = down(comp.table(m, fr, **kw)).astype(np.float16)
    np.save(comp.TP + 'st/%s_%s_%02d.npy' % (m, what, f), a); return q
if __name__ == '__main__':
    import comp; os.makedirs(comp.TP + 'st', exist_ok=True)
    from PIL import Image; m = comp.groups()['m'][..., 0]; np.save(comp.TP + 'mask.npy', np.asarray(Image.fromarray(m).resize((320, 640), Image.BOX)))
    if os.path.exists(comp.TP + 'g_over.exr'): np.save(comp.TP + 'over.npy', np.asarray(Image.fromarray(np.clip(comp.stretch(comp.exr('over'), 960, 2304)[..., 0], 0, 1)).resize((320, 640), Image.BOX)))
    quick = len(sys.argv) > 1
    jobs = [(m, 0, w) for m in MOODS for w in ('off', 'on', 'A', 'B', 'W', 'WA', 'WB')] + ([] if quick else [(m, f, 'off') for m in MOODS for f in range(1, 16)])
    with Pool(4) as p:
        for q in p.imap_unordered(job, jobs): pass
    print(len(jobs))
