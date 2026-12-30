"""A Kansas wheat field to the horizon, a dirt road, and one old wooden house. Cycles; each light by itself, over nothing (alpha).
Metres; the camera stands at 0,0 and looks along +y. The picture is lines TOPL..640 of the table, 320 wide, its horizon at line 372."""
import bpy, addon_utils, math, os, sys, random
from mathutils import Vector, Euler, noise
addon_utils.enable('cycles')
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
SC = float(os.environ.get('SCALE', '1')); SMP = int(os.environ.get('SAMPLES', '32'))
HOR, TOPL, CX = 372, 326, 152
CAM_H, FOC = 3.6, 285.0                                                # metres up; pixels a radian or so: the length of the lens in world pixels
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles')
sc = bpy.context.scene; col = sc.collection; R = random.Random(7)
def nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']
def flat(name, c, rough=0.8, metal=0, emit=None, power=0):
    m, n, l, b = nodes(name); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = power
    return m
def noisy(name, c0, c1, scale, stretch=(1, 1, 1), lo=.35, hi=.65, rough=.85, bump=0, detail=8, c2=None):
    m, n, l, b = nodes(name); t = n.new('ShaderNodeTexCoord'); p = n.new('ShaderNodeMapping'); p.inputs['Scale'].default_value = stretch; x = n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[1].position = lo, hi; e[0].color, e[1].color = (*c0, 1), (*c1, 1)
    if c2: q = e.new(min(.98, hi + .12)); q.color = (*c2, 1)
    l.new(t.outputs['Object'], p.inputs[0]); l.new(p.outputs[0], x.inputs['Vector']); l.new(x.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if bump: u = n.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .05; l.new(x.outputs[0], u.inputs['Height']); l.new(u.outputs[0], b.inputs['Normal'])
    return m
def ob(name, vs, fs, m, parent=None):
    d = bpy.data.meshes.new(name); d.from_pydata(vs, [], fs); d.update(); o = bpy.data.objects.new(name, d); col.objects.link(o)
    if m: d.materials.append(m)
    if parent: o.parent = parent
    return o
def box(name, x0, x1, y0, y1, z0, z1, m, parent=None):
    v = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return ob(name, v, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, parent)

# -- the ground: earth, and the road's two ruts -------------------------------------------------------------------
ROADX, HOUSE = float(os.environ.get('ROADX', '0')), tuple(float(v) for v in os.environ.get('HOUSE', '-11,36').split(','))
ROAD = lambda y: ROADX + 0.9 * math.sin(y * 0.035) * min(1, y / 30)                                     # noqa: E731
HALF = 1.30
earth = noisy('earth', (.10, .065, .035), (.22, .15, .085), 3, lo=.3, hi=.7, bump=.6)
dust = noisy('dust', (.21, .15, .10), (.47, .36, .25), 5.5, (1, .45, 1), .30, .70, bump=.9, detail=12)
ob('earth', [(-900, -2, 0), (900, -2, 0), (900, 6000, 0), (-900, 6000, 0)], [(0, 1, 2, 3)], earth)
vs, fs, N = [], [], 260
for i in range(N):
    y = 1.0 + 500 * (i / N) ** 2.2
    for j in range(13):
        u = -1 + j / 6; z = .085 + .05 * math.exp(-(u / .22) ** 2) - .045 * (math.exp(-((abs(u) - .55) / .16) ** 2)) + .02 * noise.noise(Vector((u * 3, y * .8, 1)))
        vs.append((ROAD(y) + u * HALF * (1 + .08 * noise.noise(Vector((u, y * .5, 5)))), y, z))
for i in range(N - 1):
    for j in range(12): a = i * 13 + j; fs.append((a, a + 1, a + 14, a + 13))
ob('road', vs, fs, dust).data.polygons.foreach_set('use_smooth', [True] * len(fs))
# -- wheat: a clump of stalks with bearded heads, laid down by the thousand -----------------------------------------
def wheatmat(name, c0, c1):
    m, n, l, b = nodes(name); i = n.new('ShaderNodeObjectInfo'); r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*c0, 1); r.color_ramp.elements[1].color = (*c1, 1)
    l.new(i.outputs['Random'], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; b.inputs['Transmission Weight'].default_value = 0; b.inputs['Subsurface Weight'].default_value = .0
    return m
stalk, head = wheatmat('stalk', (.36, .24, .085), (.56, .40, .16)), wheatmat('head', (.52, .34, .12), (.80, .58, .26))
def clump(name, n, seed):
    q = random.Random(seed); v, f, mi = [], [], []
    def blade(p, d, w, m, k=2):
        s = d.cross(Vector((q.uniform(-1, 1), q.uniform(-1, 1), .1))).normalized() * w; b = len(v); v.extend([tuple(p - s), tuple(p + s), tuple(p + d + s * .4), tuple(p + d - s * .4)]); f.append((b, b + 1, b + 2, b + 3)); mi.append(m)
    for _ in range(n):
        p = Vector((q.gauss(0, .13), q.gauss(0, .13), 0)); h = q.uniform(.68, .95); lean = Vector((q.gauss(.10, .07), q.gauss(0, .06), 0)); t = Vector((0, 0, h)) + lean
        blade(p, t, .0045, 0); blade(p + t * q.uniform(.2, .5), Vector((q.gauss(0, .10), q.gauss(0, .10), .14)), .007, 0)
        e = p + t; d = (lean * 1.6 + Vector((0, 0, .09))); d = d.normalized() * .10
        a, c = d.cross(Vector((1, 0, 0))).normalized() * .0105, d.cross(Vector((0, 1, 0))).normalized() * .0105
        for x in (a, c): b = len(v); v.extend([tuple(e - x * .6), tuple(e + x * .6), tuple(e + d * .55 + x), tuple(e + d), tuple(e + d * .55 - x)]); f.append((b, b + 1, b + 2, b + 3, b + 4)); mi.append(1)
        for _ in range(5): blade(e + d * q.uniform(.3, 1), d.normalized() * .09 + Vector((q.gauss(0, .03), q.gauss(0, .03), 0)), .0012, 1)
    o = ob(name, v, f, None); o.data.materials.append(stalk); o.data.materials.append(head); o.data.polygons.foreach_set('material_index', mi); return o
near = [clump('c%d' % k, 16, 40 + k) for k in range(4)]; far = [clump('f%d' % k, 60, 60 + k) for k in range(2)]
def lay(src, spots, size):
    """One small face a clump: they are instanced on faces."""
    for k, o in enumerate(src):
        v, f = [], []
        for x, y, s in spots[k::len(src)]:
            a = R.uniform(0, 6.283); h = s / 2; b = len(v)
            z = .10 * noise.noise(Vector((x * .13, y * .13, 0)))
            v.extend([(x + h * math.cos(a + t), y + h * math.sin(a + t), z) for t in (.785, 2.356, 3.927, 5.498)]); f.append((b, b + 1, b + 2, b + 3))
        p = ob('p' + o.name, v, f, None); p.instance_type = 'FACES'; p.use_instance_faces_scale = True; p.instance_faces_scale = size; p.show_instancer_for_render = False; o.parent = p
def free(x, y):
    if abs(x - ROAD(y)) < HALF * 1.0 + .16 * noise.noise(Vector((x, y * .7, 3))): return False
    return not (abs(x - HOUSE[0]) < 7.2 and abs(y - HOUSE[1]) < 6.0 and y > HOUSE[1] - 5.4)
def scatter(d0, d1, per, s0, s1):
    out = []; W = lambda y: 170 / FOC * y + 1.5                                                    # noqa: E731
    n = int(per * (W(d0) + W(d1)) * (d1 - d0))
    while len(out) < n:
        y = d0 + (d1 - d0) * math.sqrt(R.random()) if d0 < d1 / 3 else R.uniform(d0, d1); x = R.uniform(-W(y), W(y))
        if free(x, y): out.append((x, y, R.uniform(s0, s1)))
    return out
lay(near, scatter(1.6, 9, 24, .85, 1.12) + scatter(9, 26, 15, .85, 1.12), 1.0); lay(far, scatter(26, 95, 3.4, 1.0, 1.35), 1.6)
# beyond, a sheet of it, combed, that takes the light as the heads do
sheet = noisy('sheet', (.80, .52, .19), (1.0, .78, .36), .9, (1, .12, 1), .32, .70, .7, .8)
vs, fs = [], []
for i in range(60):
    y = 90 + 5900 * (i / 59) ** 3
    for j in range(41): x = (-1 + j / 20) * (y * .75 + 20); vs.append((x, y, (.12 if abs(x - ROAD(y)) < 3 + y * .012 else .82) + .25 * noise.noise(Vector((x * .03, y * .02, 2))) * (1 if i else 0)))
for i in range(59):
    for j in range(40): a = i * 41 + j; fs.append((a, a + 1, a + 42, a + 41))
ob('sheet', vs, fs, sheet)
# -- the house -------------------------------------------------------------------------------------------------------
root = bpy.data.objects.new('house', None); col.objects.link(root); root.location = (HOUSE[0], HOUSE[1], 0); root.rotation_euler = (0, math.radians(-1.0), math.radians(-17))
def boards(name, seed=0):
    """Old clapboard: rows of boards, most of the paint gone, the wood silver under it."""
    m, n, l, b = nodes(name); t = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(t.outputs['Object'], sp.inputs[0])
    mu = n.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 4.2; l.new(sp.outputs['Z'], mu.inputs[0]); fr = n.new('ShaderNodeMath'); fr.operation = 'FRACT'; l.new(mu.outputs[0], fr.inputs[0])
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.7, .7, 5.0); l.new(t.outputs['Object'], mp.inputs[0]); x = n.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = 1.6; x.inputs['Detail'].default_value = 9; x.inputs['Roughness'].default_value = .68; l.new(mp.outputs[0], x.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position, e[0].color = .40, (.115, .095, .078, 1); e[1].position, e[1].color = .60, (.56, .52, .45, 1); q = e.new(.50); q.color = (.27, .235, .20, 1); l.new(x.outputs[0], r.inputs[0])
    sh = n.new('ShaderNodeValToRGB'); e = sh.color_ramp.elements; e[0].position, e[0].color = 0, (.30, .30, .30, 1); e[1].position, e[1].color = .22, (1, 1, 1, 1); l.new(fr.outputs[0], sh.inputs[0])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1; l.new(r.outputs[0], mx.inputs[6]); l.new(sh.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], b.inputs['Base Color'])
    bu = n.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .7; bu.inputs['Distance'].default_value = .06; l.new(fr.outputs[0], bu.inputs['Height']); l.new(bu.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .8
    return m
wall = boards('boards'); trim = noisy('trim', (.20, .175, .15), (.60, .56, .48), 4, (1, 1, 1), .35, .62)
roof = noisy('roof', (.050, .040, .036), (.17, .12, .095), 2.4, (1, 1, 6), .3, .7, .75, .4, c2=(.27, .13, .07)); brick = noisy('brick', (.13, .055, .04), (.27, .11, .075), 6, lo=.3, hi=.7)
pane = flat('pane', (.012, .014, .02), .08); lit = flat('lit', (.02, .015, .01), .3, emit=(1.0, .56, .20), power=0)
W_, D_, E_, G_ = 7.4, 5.6, 5.3, 8.1                                    # width, depth, eaves, ridge
box('body', -W_ / 2, W_ / 2, -D_ / 2, D_ / 2, .35, E_, wall, root); box('foot', -W_ / 2 - .05, W_ / 2 + .05, -D_ / 2 - .05, D_ / 2 + .05, 0, .38, brick, root)
for s in (-1, 1): ob('gable', [(s * W_ / 2, -D_ / 2, E_), (s * W_ / 2, D_ / 2, E_), (s * W_ / 2, 0, G_)], [(0, 1, 2) if s > 0 else (2, 1, 0)], wall, root)
o, t = .42, .14
for s in (-1, 1):
    y0, z0 = s * (D_ / 2 + o), E_ - o * (G_ - E_) / (D_ / 2); v = [(x, y, z + q) for q in (0, t) for x, y, z in ((-W_ / 2 - o, y0, z0), (W_ / 2 + o, y0, z0), (W_ / 2 + o, 0, G_), (-W_ / 2 - o, 0, G_))]
    ob('roof', v, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], roof, root)
for x in (-W_ / 2 - .03, W_ / 2 + .03):
    for y in (-D_ / 2 - .03, D_ / 2 + .03): box('corner', x - .09, x + .09, y - .09, y + .09, .35, E_, trim, root)
box('chim', -.35 + 2.2, .35 + 2.2, -.3, .3, 6.6, 9.0, brick, root); box('chimcap', 1.78, 2.62, -.37, .37, 8.85, 9.02, brick, root)
def window(face, u, z, w=.85, h=1.45, on=False):
    """face: 'f' the front (y = -D/2) or 'r' the right gable (x = W/2)."""
    g = lit if on else pane; e = .10
    def b(n, u0, u1, z0, z1, d0, d1, m):
        if face == 'f': box(n, u0, u1, -D_ / 2 - d1, -D_ / 2 - d0, z0, z1, m, root)
        else: box(n, W_ / 2 + d0, W_ / 2 + d1, u0, u1, z0, z1, m, root)
    b('fr', u - w / 2 - e, u + w / 2 + e, z - e, z + h + e, .0, .07, trim); b('gl', u - w / 2, u + w / 2, z, z + h, .07, .085, g); b('mu', u - w / 2, u + w / 2, z + h / 2 - .035, z + h / 2 + .035, .085, .12, trim); b('mv', u - .025, u + .025, z, z + h, .085, .11, trim); b('sill', u - w / 2 - .16, u + w / 2 + .16, z - e - .08, z - e, .0, .17, trim)
for u, on in ((-2.4, False), (0, False), (2.4, True)): window('f', u, 3.35, on=on)
window('f', -2.45, 1.05, on=True); window('f', 2.45, 1.05); window('r', -1.25, 1.05); window('r', 1.25, 1.05, on=False); window('r', 0, 3.45); window('r', 0, 6.0, .55, .8)
box('door', -.5, .5, -D_ / 2 - .08, -D_ / 2, .4, 2.55, flat('door', (.12, .035, .025), .6), root); box('doorf', -.62, .62, -D_ / 2 - .05, -D_ / 2, .4, 2.68, trim, root)
# the porch: it sags
PD = 1.9
box('deck', -W_ / 2 + .2, W_ / 2 - .2, -D_ / 2 - PD, -D_ / 2, .28, .42, trim, root)
ob('proof', [(-W_ / 2 - .05, -D_ / 2 - PD - .25, 2.68), (W_ / 2 + .05, -D_ / 2 - PD - .25, 2.55), (W_ / 2 + .05, -D_ / 2, 3.12), (-W_ / 2 - .05, -D_ / 2, 3.12), (-W_ / 2 - .05, -D_ / 2 - PD - .25, 2.80), (W_ / 2 + .05, -D_ / 2 - PD - .25, 2.67), (W_ / 2 + .05, -D_ / 2, 3.24), (-W_ / 2 - .05, -D_ / 2, 3.24)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], roof, root)
for k in range(5): x = -W_ / 2 + .4 + k * (W_ - .8) / 4; box('pp', x - .07, x + .07, -D_ / 2 - PD + .05, -D_ / 2 - PD + .19, .4, 2.66 - .03 * k, trim, root)
box('step', -.8, .8, -D_ / 2 - PD - .7, -D_ / 2 - PD, 0, .2, trim, root)
# posts of an old fence along the road
post = noisy('post', (.10, .08, .065), (.26, .22, .18), 5, (1, 1, .3))
for s in (-1, 1):
    y = 7.5
    while y < 95: x = ROAD(y) + s * (HALF + .55) + R.uniform(-.05, .05); q = box('fp', -.05, .05, -.05, .05, 0, 1.25 + R.uniform(-.1, .08), post); q.location = (x, y, 0); q.rotation_euler = (R.gauss(0, .06), R.gauss(0, .07), R.uniform(0, 1.5)); y += 4.2 + R.uniform(-.3, .3)
# -- the camera: level, its picture shifted, so that uprights stay upright --------------------------------------------
wd, ht = 320, (640 - TOPL) * 1.2
d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', d); col.objects.link(cam); sc.camera = cam; cam.location = (0, 0, CAM_H); cam.rotation_euler = (math.pi / 2, 0, 0)
d.sensor_fit = 'HORIZONTAL'; d.sensor_width = 36; d.lens = 36 * FOC / wd; d.shift_x = (wd / 2 - CX) / wd; d.shift_y = -((TOPL + 640) / 2 - HOR) * 1.2 / wd; d.clip_end = 9000; d.clip_start = .3
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = int(wd * SC), int(round(ht * SC)); r.film_transparent = True; sc.view_settings.view_transform = 'Raw'
c = sc.cycles; c.samples = SMP; c.use_denoising = True; c.max_bounces = 4; c.device = 'CPU'
r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.color_mode = 'RGBA'
def sun(name, to, ang):
    l = bpy.data.lights.new(name, 'SUN'); l.angle = math.radians(ang); o = bpy.data.objects.new(name, l); col.objects.link(o); o.rotation_euler = Vector(to).to_track_quat('Z', 'Y').to_euler(); l.energy = 0; return l
L = dict(low=sun('low', (-0.90, -0.30, 0.24), 3), high=sun('high', (-0.70, -0.50, 0.62), 2), back=sun('back', (0.25, 0.85, 0.50), 30))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1)
def shoot(what):
    for k, l in L.items(): l.energy = 3.14 if k == what else 0
    bg.inputs[1].default_value = 1.0 if what == 'sky' else 0.0; lit.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.0 if what == 'win' else 0.0
    r.filepath = P + os.environ.get('FIELD', 'field') + '_%s.exr' % what; bpy.ops.render.render(write_still=True)
for k in sys.argv[1:] or ('low', 'high', 'back', 'sky', 'win'): shoot(k)
print('field done')
