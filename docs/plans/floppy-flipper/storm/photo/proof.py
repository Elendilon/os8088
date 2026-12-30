"""The proof table: a classic fan round the storm. Run in Blender's Python: writes light groups as EXR."""
import sys, os, math
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from table import *                                                    # noqa: F403
import layout as LY
TP = P + 't_' + LY.NAME + '/'; os.makedirs(TP, exist_ok=True)
SC = int(os.environ.get('SCALE', '2')); SMP = int(os.environ.get('SAMPLES', '64'))
# the playfield, plain grey: the art is laid on afterwards
pf = mesh('playfield', [(-40, 40, 0), (360, 40, 0), (360, -820, 0), (-40, -820, 0)], [(0, 3, 2, 1)], mat('grey', (GREY,) * 3, 0, 0.9))
# cabinet and rails
prism('left', [(-30, -20), (11, -20), (11, 660), (-30, 660)], 0, 34, woodm, 1.5); prism('right', [(309.5, -20), (350, -20), (350, 660), (309.5, 660)], 0, 34, woodm, 1.5)
prism('head', [(-30, -20), (350, -20), (350, 2.5), (-30, 2.5)], 0, 34, woodm, 1.5)
for x in (9.0, 311.5): tube('siderail', [(x, -20, 35), (x, 660, 35)], 2.4, chrome)
strip('outer', LY.OUTER, 3.4, 20, steel)
if LY.LANE: strip('lane', LY.LANE, 3.2, 20, steel); tube('gate', [(LY.LANE[1][0], LY.LANE[1][1], 12), (307, 116, 12)], .9, chrome)
for i, g in enumerate(LY.GUIDES): strip('g%d' % i, g, 3.4, 17, steel)
for i, (a, b) in enumerate(LY.DIVIDERS):
    prism('div%d' % i, [(a[0] - 3, a[1] + 2), (a[0], a[1] - 1), (a[0] + 3, a[1] + 2), (b[0] + 3, b[1] - 2), (b[0], b[1] + 1), (b[0] - 3, b[1] - 2)], 0, 15, cream, 1.2); screw((a[0], a[1] + 4), 15); screw((b[0], b[1] - 4), 15)
for q in LY.POSTS: post(q); ring(q)
for pts in LY.BANDS:
    for q in pts: post(q)
    band(pts, rubber_w)
for at, n, tex, c in LY.BUMPERS: bumper(at, n, P + 'tex/' + tex, c)
for i, tri in enumerate(LY.SLINGS): sling(tri, P + 'tex/sling%d.png' % i, 'gi')
for i, (bid, a, b, word, d) in enumerate(LY.BANKS): drops(a, b, len(word), [P + 'tex/f_%s.png' % ('gold' if bid[:3] in ('sun', 'ks0', 'ks2', 'ks4', 'lin') else 'blue' if bid[:2] in ('ha',) else 'blank')] * len(word), d)
for i, (n, x, l, d) in enumerate(LY.STANDUPS):
    s = d[0]; m = lampmat(n, (1.0, 0.75, 0.2), 2.0); prism('su', [(x - 1.7, l - 8.5), (x + 1.7, l - 8.5), (x + 1.7, l + 8.5), (x - 1.7, l + 8.5)], 1, 15, m, 0.6); prism('sub', sorted([(x - s * 6, l - 6), (x - s * 1.8, l - 6), (x - s * 1.8, l + 6), (x - s * 6, l + 6)], key=lambda q: 0), 0, 8, steel, 0.5)
for i, (name, pts, c, on) in enumerate(LY.INSERTS): insert(name, pts, c, on)
for at in LY.HOLES:
    lathe('hole', [(8.6, 0.4), (8.4, -3), (7, -9), (0.1, -10)], at, dark, 0); lathe('rim', [(8.4, 0.5), (9.0, 1.1), (10.4, 0.9), (10.8, 0.1)], at, chrome)
    prism('holecover', disc(at, 8.5), 0.02, 0.06, mat('void', (0.003, 0.003, 0.004), 0, 0.6), 0)
for (x, l) in LY.SPINNERS:
    prism('spin', [(x - 11, l - 3.4), (x + 11, l - 3.4), (x + 11, l + 3.4), (x - 11, l + 3.4)], 12, 13, mat('spinner', (0.75, 0.05, 0.05), 0, 0.15, coat=1), 0.3); tube('axle', [(x - 14, l, 12.5), (x + 14, l, 12.5)], 0.7, chrome)
# displays: a black bezel with screws round a dark window
for x, l in LY.DISPLAYS:
    prism('bezel', [(x - 7, l - 6), (x + 135, l - 6), (x + 135, l + 54), (x - 7, l + 54)], 0, 3.2, mat('bez', (0.012, 0.012, 0.016), 0, 0.42, coat=0.15), 1.0)
    prism('glass', [(x, l), (x + 128, l), (x + 128, l + 48), (x, l + 48)], 3.2, 3.4, mat('void', (0.003, 0.003, 0.004), 0, 0.6), 0)
    strip('trim', [(x - 2, l - 1.7), (x + 130, l - 1.7), (x + 130, l + 49.7), (x - 2, l + 49.7), (x - 2, l - 1.7)], 1.1, 4.0, chrome)
    for a in (-4.6, 132.6):
        for b in (-3.8, 51.8): screw((x + a, l + b), 3.2, 1.5)
# apron, cards, plunger
ap = mat('apron', (0.018, 0.026, 0.050), 0.0, 0.45, coat=0.2)
for q in LY.APRON: prism('apron', q, 0, 22, ap, 1.4)
for i, (x0, y0, x1, y1) in enumerate(LY.CARDS): plate('card%d' % i, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 22.0, P + 'tex/card%d.png' % i, 0.5)
if LY.LANE: tube('rod', [(298.5, 566, 8), (298.5, 660, 8)], 2.2, chrome); lathe('knob', [(0.1, 4), (3, 3.6), (4.4, 1.6), (4.4, 0), (0.1, -0.1)], (298.5, 566), chrome, 6)
co = [(298.5 + 4.6 * math.cos(t * 0.7), 576 + t * 0.42 * 0.8, 8 + 4.6 * math.sin(t * 0.7)) for t in range(150)]; LY.LANE and tube('spring', co, 0.75, steel)
# lights
area('key', (-420, -260, 520), (260, 420), 5.2e6, (1.0, 0.86, 0.70)); area('fill', (160, -300, 900), (700, 1100), 7.0e6, (0.86, 0.92, 1.0)); area('rim', (560, 120, 380), (120, 700), 2.2e6, (0.75, 0.85, 1.0))
area('strip', (90, -420, 300), (12, 900), 5.0e5)
for i, (x, l) in enumerate(LY.GI): bulb((x, l), 10, (1.0, 0.70, 0.40), 'gi', 1100)
for o in bpy.data.objects:
    if o.name in ('fill', 'key'): o.visible_glossy = False
setup(320 * SC, int(round(768 * math.cos(math.radians(TILT)) * SC)), SMP)
what = sys.argv[1:] or ['key', 'fill', 'gi', 'lamps', 'mask']
if 'key' in what: shoot(TP + 'g_key.exr', ('key', 'strip'))
if 'fill' in what: shoot(TP + 'g_fill.exr', ('fill', 'rim', 'strip'), amb=0.05)
if 'gi' in what: shoot(TP + 'g_gi.exr', ('gi',))
if 'lamps' in what: shoot(TP + 'g_lamps.exr', (), tuple(LAMPS))
if 'mask' in what:
    bk = mat('blk', (0, 0, 0), 0, 1.0); wt = mat('wht', (0, 0, 0), 0, 1.0, emit=(1, 1, 1), power=1.0)
    bk.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0
    for o in bpy.data.objects:
        if hasattr(o.data, 'materials'): o.data.materials.clear(); o.data.materials.append(wt if o.name == 'playfield' else bk)
    LAMPS.clear(); sc.cycles.samples = 32; shoot(TP + 'g_mask.exr')
print('done')
