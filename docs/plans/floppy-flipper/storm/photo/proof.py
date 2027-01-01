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
def hardware(Q):
    for i, g in enumerate(Q.GUIDES): strip('g%d' % i, g, 3.4, 17, steel)
    for i, (a, b) in enumerate(Q.DIVIDERS):
        prism('div%d' % i, [(a[0] - 3, a[1] + 2), (a[0], a[1] - 1), (a[0] + 3, a[1] + 2), (b[0] + 3, b[1] - 2), (b[0], b[1] + 1), (b[0] - 3, b[1] - 2)], 0, 15, cream, 1.2); screw((a[0], a[1] + 4), 15); screw((b[0], b[1] - 4), 15)
    for q in Q.POSTS: post(q); ring(q)
    for pts in Q.BANDS:
        for q in pts: post(q)
        band(pts, rubber_w)
    for at, n, tex, c in Q.BUMPERS: bumper(at, n, P + 'tex/' + tex, c)
    for i, tri in enumerate(Q.SLINGS): sling(tri, P + 'tex/sling%d.png' % i, 'gi')
    for i, (bid, a, b, word, d) in enumerate(Q.BANKS): drops(a, b, len(word), [P + 'tex/f_%s.png' % ('gold' if bid[:3] in ('sun', 'ks0', 'ks2', 'ks4', 'lin', 'eye') else 'blue' if bid[:2] in ('ha',) or bid[:3] in ('anv', 'ice', 'col') else 'blank')] * len(word), d)
    for i, (n, x, l, d) in enumerate(Q.STANDUPS):
        s = d[0]; m = lampmat(n, (1.0, 0.75, 0.2), 2.0); prism('su', [(x - 1.7, l - 8.5), (x + 1.7, l - 8.5), (x + 1.7, l + 8.5), (x - 1.7, l + 8.5)], 1, 15, m, 0.6); prism('sub', sorted([(x - s * 6, l - 6), (x - s * 1.8, l - 6), (x - s * 1.8, l + 6), (x - s * 6, l + 6)], key=lambda q: 0), 0, 8, steel, 0.5)
    for i, (name, pts, c, on) in enumerate(Q.INSERTS): insert(name, pts, c, on)
    for at in Q.HOLES:
        lathe('hole', [(8.6, 0.4), (8.4, -3), (7, -9), (0.1, -10)], at, dark, 0); lathe('rim', [(8.4, 0.5), (9.0, 1.1), (10.4, 0.9), (10.8, 0.1)], at, chrome)
        prism('holecover', disc(at, 8.5), 0.02, 0.06, mat('void', (0.003, 0.003, 0.004), 0, 0.6), 0)
    for (x, l) in Q.SPINNERS:
        prism('spin', [(x - 11, l - 3.4), (x + 11, l - 3.4), (x + 11, l + 3.4), (x - 11, l + 3.4)], 12, 13, mat('spinner', (0.75, 0.05, 0.05), 0, 0.15, coat=1), 0.3); tube('axle', [(x - 14, l, 12.5), (x + 14, l, 12.5)], 0.7, chrome)
OVER = set()                                                                                 # what a ball on the floor is drawn under
for Q_ in LY.PARTS:
    n_ = set(bpy.data.objects); hardware(Q_); new = set(bpy.data.objects) - n_
    if Q_.z:
        for o in new: o.location.z += Q_.z
        OVER |= {o.name for o in new}
# ---- a deck: a clear sheet on pillars, its edge bright, and a line printed round it
def sheet():
    m = bpy.data.materials.new('sheet'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o = n.new('ShaderNodeOutputMaterial'); t = n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.84, .90, .95, 1); g = n.new('ShaderNodeBsdfGlossy'); g.inputs[0].default_value = (1, 1, 1, 1); g.inputs[1].default_value = .12
    x = n.new('ShaderNodeMixShader'); x.inputs[0].default_value = .06; l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m
SHEET = sheet() if LY.DECKS or LY.RAILS else None; edge = mat('edge', (.62, .80, .92), 0, .18, coat=1); CLEAR = set()
def under(f, *a, **k): n_ = set(bpy.data.objects); f(*a, **k); new = {o.name for o in set(bpy.data.objects) - n_}; OVER.update(new); return new
for q in LY.DECKS:
    CLEAR |= under(mesh, 'deck', [tuple(V(x, y, LY.DECK - .6)) for x, y in q], [tuple(range(len(q)))], SHEET); under(strip, 'deckedge', q + q[:1], 1.5, LY.DECK + .4, edge, LY.DECK - 2.6, .3)
# ---- a rail: the ramp's clear trough with its two walls, then wires and their hoops. pts: x, line, height
def sides(p, w):
    q = [Vector((a[0], a[1] * A)) for a in p]; L_, R_ = [], []
    for i in range(len(q)):
        d = (q[min(i + 1, len(q) - 1)] - q[max(i - 1, 0)]).normalized(); n = Vector((-d.y, d.x)) * w; L_.append((q[i].x + n.x, (q[i].y + n.y) / A)); R_.append((q[i].x - n.x, (q[i].y - n.y) / A))
    return L_, R_
def fine(p):
    """Catmull and Rom's curve through the points, a step every four pixels."""
    o = []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]; n = max(2, int(math.dist(b[:2], c[:2]) / 4))
        for k in range(n): t = k / n; o.append(tuple(.5 * (2 * v + (w - u) * t + (2 * u - 5 * v + 4 * w - x) * t * t + (3 * v - u - 3 * w + x) * t ** 3) for u, v, w, x in zip(a, b, c, d)))
    return o + [tuple(p[-1])]
for r_ in LY.RAILS:
    k = r_['wire']; solid, wire = r_['pts'][:k + 1] if k else [], r_['pts'][k:]
    if len(solid) > 1:
        p = [tuple(a) for a in solid]; p = [tuple(u + (v - u) * t / 6 for u, v in zip(a, b)) for a, b in zip(p, p[1:]) for t in range(6)] + [p[-1]]; a, b = sides(p, 10.5)
        vs = [tuple(V(x, y, h[2] + .5)) for s in (a, b) for (x, y), h in zip(s, p)]; n = len(p); CLEAR |= under(mesh, 'trough', vs, [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], SHEET)
        for s in (a, b):
            vs = [tuple(V(x, y, h[2] + z)) for (x, y), h in zip(s, p) for z in (0, 9)]; o = under(mesh, 'wallr', vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n - 1)], edge); m_ = bpy.data.objects[list(o)[0]].modifiers.new('s', 'SOLIDIFY'); m_.thickness = 1.5; m_.offset = 0
        (x0, y0), (x1, y1) = a[0], b[0]; d = (p[1][0] - p[0][0], p[1][1] - p[0][1]); e = math.hypot(*d); d = (d[0] / e * 5, d[1] / e * 5); prism('flap', [(x0 - d[0], y0 - d[1]), (x1 - d[0], y1 - d[1]), (x1 + d[0], y1 + d[1]), (x0 + d[0], y0 + d[1])], .1, .9, steel, .2)
    if len(wire) > 1:
        p = fine([tuple(a) for a in wire]); a, b = sides(p, 8.4)
        for s in (a, b): under(tube, 'wire', [(x, y, h[2] + 7.5) for (x, y), h in zip(s, p)], 1.0, chrome)
        for i in list(range(0, len(p), 8)) + [len(p) - 1]:
            (xa, ya), (xb, yb) = a[i], b[i]; cx, cy, h = p[i]; under(tube, 'hoop', [(cx + (xa - cx) * math.cos(t), cy + (ya - cy) * math.cos(t), h + 7.5 - 8 * math.sin(t)) for t in [math.pi * j / 10 for j in range(11)]], .8, chrome)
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
        if o.name in CLEAR: o.hide_render = True
        elif hasattr(o.data, 'materials'): o.data.materials.clear(); o.data.materials.append(wt if o.name == 'playfield' else bk)
    LAMPS.clear(); sc.cycles.samples = 32; shoot(TP + 'g_mask.exr')
    if OVER:
        for o in bpy.data.objects:
            if hasattr(o.data, 'materials') and o.name not in CLEAR: o.data.materials.clear(); o.data.materials.append(wt if o.name in OVER else bk)
        shoot(TP + 'g_over.exr')
print('done')
