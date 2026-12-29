"""The table in three dimensions: rails, posts, rubbers, bumpers, plastics, inserts, seen from above and a little from the foot. Cycles.
Everything is in world pixels across, TRUE units down (y = line x 1.2), z up. Renders LIGHT GROUPS over a plain grey playfield."""
import bpy, addon_utils, math, os, sys, json
from mathutils import Vector
addon_utils.enable('cycles')
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
A = 1.2
TILT = 13.0
GREY = 0.35
bpy.ops.wm.read_factory_settings(use_empty=True)
addon_utils.enable('cycles')
sc = bpy.context.scene
col = sc.collection
V = lambda x, l, z=0.0: Vector((x, -l * A, z))                                  # noqa: E731

# ---------------------------------------------------------------- materials
MATS = {}
def mat(name, base=(0.5, 0.5, 0.5), metal=0.0, rough=0.4, trans=0.0, coat=0.0, emit=None, power=0.0, sss=0.0, ior=1.49, bump=0.0, bscale=1.0, alpha=1.0):
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; b = n.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    b.inputs['Transmission Weight'].default_value = trans; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.05
    b.inputs['IOR'].default_value = ior; b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Alpha'].default_value = alpha
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = power
    if bump:
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = bscale; t.inputs['Detail'].default_value = 6
        g = n.new('ShaderNodeBump'); g.inputs['Strength'].default_value = bump; g.inputs['Distance'].default_value = 0.4
        c = n.new('ShaderNodeTexCoord'); m.node_tree.links.new(c.outputs['Object'], t.inputs['Vector'])
        m.node_tree.links.new(t.outputs['Fac'] if 'Fac' in t.outputs else t.outputs[0], g.inputs['Height']); m.node_tree.links.new(g.outputs['Normal'], b.inputs['Normal'])
    MATS[name] = m
    return m
chrome = mat('chrome', (0.82, 0.84, 0.88), 1, 0.10)
steel = mat('steel', (0.80, 0.83, 0.88), 0.45, 0.38, coat=0.4)
dark = mat('dark', (0.02, 0.02, 0.025), 0, 0.30, coat=0.5)
rubber_w = mat('rubw', (0.80, 0.78, 0.72), 0, 0.55, sss=0.1)
rubber_r = mat('rubr', (0.55, 0.03, 0.03), 0, 0.45, sss=0.1)
rubber_k = mat('rubk', (0.03, 0.03, 0.035), 0, 0.5)
cream = mat('cream', (0.82, 0.78, 0.68), 0, 0.28, coat=0.6)
clearp = mat('clear', (0.95, 0.97, 1.0), 0, 0.04, trans=1.0)

def wood():
    m = bpy.data.materials.new('wood'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n.get('Principled BSDF')
    c = n.new('ShaderNodeTexCoord'); p = n.new('ShaderNodeMapping'); p.inputs['Scale'].default_value = (0.35, 0.014, 0.35)
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 1.0; t.inputs['Detail'].default_value = 8; t.inputs['Distortion'].default_value = 1.2
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = 0.35; r.color_ramp.elements[0].color = (0.018, 0.007, 0.004, 1); r.color_ramp.elements[1].position = 0.7; r.color_ramp.elements[1].color = (0.13, 0.050, 0.020, 1)
    l.new(c.outputs['Object'], p.inputs[0]); l.new(p.outputs[0], t.inputs['Vector']); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.30; b.inputs['Coat Weight'].default_value = 0.7; b.inputs['Coat Roughness'].default_value = 0.08
    return m
woodm = wood()

def picture(name, path, rough=0.12, trans=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; b = n.get('Principled BSDF')
    i = n.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path); l.new(i.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; b.inputs['Coat Weight'].default_value = 0.6; b.inputs['Coat Roughness'].default_value = 0.03
    if emit: l.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m

# ---------------------------------------------------------------- shapes
def obj(name, data, m, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, data); o.location = loc; col.objects.link(o)
    if m: data.materials.append(m)
    return o
def mesh(name, vs, fs, m, smooth=False):
    d = bpy.data.meshes.new(name); d.from_pydata(vs, [], fs); d.update()
    if smooth: d.polygons.foreach_set('use_smooth', [True] * len(d.polygons))
    return obj(name, d, m)
def bevel(o, w=0.6, seg=3):
    b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.harden_normals = False
    return o
def prism(name, pts, z0, z1, m, bv=0.6):
    """pts: (x, line), any way round."""
    p = [V(*q) for q in pts]
    a = sum(p[i].x * p[(i + 1) % len(p)].y - p[(i + 1) % len(p)].x * p[i].y for i in range(len(p)))
    if a < 0: p = p[::-1]
    n = len(p)
    vs = [(q.x, q.y, z0) for q in p] + [(q.x, q.y, z1) for q in p]
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    o = mesh(name, vs, fs, m)
    return bevel(o, bv) if bv else o
def tube(name, pts, r, m, z=8.0, closed=False, res=6):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(pts) - 1)
    for q, p in zip(s.points, pts):
        v = V(p[0], p[1], p[2] if len(p) > 2 else z); q.co = (*v, 1)
    s.use_cyclic_u = closed
    if len(pts) > 3: s.use_smooth = True
    return obj(name, c, m)
def lathe(name, prof, at, m, z=0.0, n=48):
    """prof: (r, z) from the middle top outward and down."""
    vs, fs = [], []
    c = V(at[0], at[1])
    for r, h in prof:
        for k in range(n):
            a = 2 * math.pi * k / n; vs.append((c.x + r * math.cos(a), c.y + r * math.sin(a), z + h))
    for j in range(len(prof) - 1):
        for k in range(n):
            q = (k + 1) % n; fs.append((j * n + k, (j + 1) * n + k, (j + 1) * n + q, j * n + q))
    fs.append(tuple(range(n)))
    return mesh(name, vs, fs, m, True)
def smooth_line(pts, r=30, n=10):
    """Round the corners of (x, line) points; r in true units."""
    p = [Vector((x, y * A)) for x, y in pts]; out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        u, v = (a - b), (c - b); k = min(r, u.length * 0.49, v.length * 0.49); s, e = b + u.normalized() * k, b + v.normalized() * k
        for i in range(n + 1):
            t = i / n; out.append(s * (1 - t) ** 2 + b * 2 * t * (1 - t) + e * t * t)
    out.append(p[-1])
    return [(q.x, q.y / A) for q in out]
def strip(name, pts, w, z1, m, z0=0.0, bv=0.5):
    """A standing strip of metal along points: a lane guide."""
    p = [Vector((x, y * A)) for x, y in pts]; L, R = [], []
    for i, q in enumerate(p):
        d = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized(); nrm = Vector((-d.y, d.x)) * w / 2
        L.append(q + nrm); R.append(q - nrm)
    vs, fs = [], []
    for a, b in zip(L, R): vs += [(a.x, -a.y, z0), (b.x, -b.y, z0), (b.x, -b.y, z1), (a.x, -a.y, z1)]
    for i in range(len(p) - 1):
        q = i * 4
        for k in range(4): fs.append((q + k, q + (k + 1) % 4, q + 4 + (k + 1) % 4, q + 4 + k))
    fs += [(0, 3, 2, 1), tuple(len(vs) - 4 + k for k in range(4))]
    o = mesh(name, vs, fs, m); bpy.context.view_layer.objects.active = o
    import bmesh
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
    return bevel(o, bv, 2)
def screw(at, z, r=2.0):
    lathe('screw', [(0.1, 1.2), (r * 0.6, 1.0), (r, 0.2), (r, -0.3)], at, chrome, z, 20)
    prism('slot', [(at[0] - r * 0.75, at[1] - 0.25), (at[0] + r * 0.75, at[1] - 0.25), (at[0] + r * 0.75, at[1] + 0.25), (at[0] - r * 0.75, at[1] + 0.25)], z + 0.8, z + 1.3, dark, 0)
def post(at, m=None, h=17, r=3.0):
    m = m or mat('postred', (0.75, 0.05, 0.04), 0, 0.12, trans=0.55, ior=1.49)
    lathe('post', [(0.1, h), (r * 0.75, h), (r, h - 1), (r * 0.72, h - 4), (r * 0.72, 5), (r, 3), (r * 1.15, 0)], at, m, 0, 24)
    lathe('nut', [(0.1, 2.0), (1.5, 1.9), (1.7, 0)], at, chrome, h, 6)
def ring(at, r=4.2, t=1.5, m=None, z=8):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, location=V(at[0], at[1], z), major_segments=32, minor_segments=10)
    o = bpy.context.object; o.data.materials.append(m or rubber_w); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
def band(pts, m=None, r=1.5, z=8.5):
    """A rubber stretched round posts: the outline of circles of 3.6 at each."""
    P_ = [Vector((x, y * A)) for x, y in pts]; c = sum(P_, Vector((0, 0))) / len(P_); out = []
    n = len(P_)
    for i in range(n):
        a, b, d = P_[i - 1], P_[i], P_[(i + 1) % n]
        def nrm(p, q):
            e = (q - p).normalized(); k = Vector((-e.y, e.x)); return k if k.dot((p + q) / 2 - c) > 0 else -k
        s, e = nrm(a, b), nrm(b, d); t0 = math.atan2(s.y, s.x); t1 = math.atan2(e.y, e.x); dt = (t1 - t0 + math.pi) % (2 * math.pi) - math.pi
        for k in range(7):
            t = t0 + dt * k / 6; out.append((b.x + 3.7 * math.cos(t), (b.y + 3.7 * math.sin(t)) / A))
    tube('band', out, r, m or rubber_w, z, True)
def plate(name, pts, z, path=None, t=1.6, m=None, uv=None):
    """A printed plastic: art under a clear glossy sheet."""
    o = prism(name, pts, z, z + t, m or picture(name, path, 0.08), 0.45)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]; x0, x1, y0, y1 = uv or (min(xs), max(xs), min(ys), max(ys))
    u = o.data.uv_layers.new(name='uv')
    for lp in o.data.loops:
        v = o.data.vertices[lp.vertex_index].co; u.data[lp.index].uv = ((v.x - x0) / (x1 - x0), 1 - (-v.y / A - y0) / (y1 - y0))
    return o

# ---------------------------------------------------------------- lamps: groups of emitters switched by render layer state
LAMPS = {}
def lampmat(name, c, on=3.0, off=0.10, trans=0.35, rough=0.25):
    m = mat('L_' + name, tuple(v * 0.75 + 0.02 for v in c), 0, rough, trans=0.0, coat=0.8, emit=c, power=0.0, bump=0.25, bscale=0.9)
    LAMPS[name] = (m, on)
    return m
def insert(name, pts, c, on=3.0):
    """A plastic insert flush with the wood, with a steel-dark rim printed round it."""
    prism('ins_' + name, pts, -0.8, 0.35, lampmat(name, c, on), 0.25)
def disc(at, r, n=36): return [(at[0] + r * math.cos(2 * math.pi * k / n), at[1] + r * math.sin(2 * math.pi * k / n) / A) for k in range(n)]
def arrow(at, r, deg):
    a = math.radians(deg); q = [(1.35, 0), (0, 0.95), (0, 0.42), (-1.15, 0.42), (-1.15, -0.42), (0, -0.42), (0, -0.95)]
    return [(at[0] + r * (u * math.cos(a) - v * math.sin(a)), at[1] + r * (u * math.sin(a) + v * math.cos(a)) / A) for u, v in q]
def bolt(at, r): return [(at[0] + r * u, at[1] + r * v / A) for u, v in ((0.35, -1.3), (-0.62, 0.15), (-0.05, 0.15), (-0.35, 1.3), (0.66, -0.25), (0.08, -0.25))]
def drop(at, r):
    q = [(0, -1.35)] + [(0.78 * math.cos(math.radians(t)), 0.28 + 0.78 * math.sin(math.radians(t))) for t in range(-28, 209, 12)]
    return [(at[0] + r * u, at[1] + r * v / A) for u, v in q]
def bulb(at, z, c, name, watts=900, r=1.6):
    """A lamp under a plastic or a cap: it lights what is round it."""
    d = bpy.data.lights.new('bulb_' + name, 'POINT'); d.color = c; d.energy = 0; d.shadow_soft_size = r; d['on'] = watts; d['name'] = name
    obj('bulb_' + name, d, None, V(at[0], at[1], z))

def bumper(at, name, path, c, r=16.0):
    lathe('skirt', [(r * 0.60, 7.0), (r * 0.80, 5.0), (r * 0.98, 2.2), (r, 1.2), (r, 0.4)], at, cream)
    lathe('body', [(r * 0.42, 24), (r * 0.42, 5)], at, mat('bbody', (0.85, 0.82, 0.76), 0, 0.3))
    lathe('bring', [(r * 0.86, 12.0), (r * 0.97, 12.3), (r * 1.0, 11.4), (r * 0.95, 10.4), (r * 0.86, 10.8), (r * 0.86, 12.0)], at, chrome)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5; q = (at[0] + r * 0.80 * math.cos(a), at[1] + r * 0.80 * math.sin(a) / A); tube('rod', [(q[0], q[1], 1), (q[0], q[1], 11)], 0.9, chrome)
    m = picture('cap_' + name, path, 0.10); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value = 0.25
    i = [n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'][0]; m.node_tree.links.new(i.outputs[0], b.inputs['Emission Color']); LAMPS[name] = (m, 1.7)
    o = lathe('cap', [(0.1, 31.0), (r * 0.30, 30.7), (r * 0.60, 29.6), (r * 0.80, 27.8), (r * 0.86, 26.0), (r * 0.84, 24.6)], at, m)
    u = o.data.uv_layers.new(name='uv'); c0 = V(*at)
    for lp in o.data.loops:
        v = o.data.vertices[lp.vertex_index].co; u.data[lp.index].uv = (0.5 + (v.x - c0.x) / (r * 1.76), 0.5 + (v.y - c0.y) / (r * 1.76))
    bulb(at, 16, c, name, 2600)

def sling(tri, path, gi):
    for q in tri: post(q)
    band(tri, rubber_w)
    c = (sum(q[0] for q in tri) / 3, sum(q[1] for q in tri) / 3); k = 1.22
    big = [(c[0] + (q[0] - c[0]) * k, c[1] + (q[1] - c[1]) * k) for q in tri]
    plate('slingp%d' % int(tri[0][0]), smooth_line([((big[0][0] + big[1][0]) / 2, (big[0][1] + big[1][1]) / 2), big[1], big[2], big[0], ((big[0][0] + big[1][0]) / 2, (big[0][1] + big[1][1]) / 2)], 7, 6)[:-1], 19.0, path)
    for q in tri: screw(q, 20.6)
    bulb(c, 9, (1.0, 0.72, 0.42), gi, 1500)
def drops(a, b, n, tops, lean=(-1, 0)):
    """A bank of drop targets from a to b (x, line), faces toward lean; seen from above one sees their tops and a lit face."""
    for k in range(n):
        f0, f1 = k / n, (k + 1) / n; g = 0.06
        p0 = (a[0] + (b[0] - a[0]) * (f0 + g / n), a[1] + (b[1] - a[1]) * (f0 + g / n)); p1 = (a[0] + (b[0] - a[0]) * (f1 - g / n), a[1] + (b[1] - a[1]) * (f1 - g / n))
        t = 5.4; q = [p0, p1, (p1[0] - lean[0] * t, p1[1] - lean[1] * t), (p0[0] - lean[0] * t, p0[1] - lean[1] * t)]
        plate('dt%d_%d' % (k, int(a[0])), q, 0.5, tops[k], 15)
def gate(a, b, z=14): tube('gate', [(a[0], a[1], z), (b[0], b[1], z)], 0.8, chrome)

# ---------------------------------------------------------------- render
def setup(w, h, samples):
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = samples; c.use_denoising = True; c.max_bounces = 8; c.transparent_max_bounces = 8; c.device = 'CPU'
    sc.render.resolution_x, sc.render.resolution_y = w, h; sc.view_settings.view_transform = 'Raw'
    sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '16'; sc.render.film_transparent = False
    d = bpy.data.cameras.new('cam'); d.type = 'ORTHO'; o = obj('cam', d, None); sc.camera = o
    t = math.radians(TILT); o.rotation_euler = (t, 0, 0)
    # the playfield 320 x 768 fills the frame: its height is seen shortened by cos(tilt), and stretched back afterwards
    mid = V(160, 320); o.location = mid + Vector((0, -math.sin(t) * 900, math.cos(t) * 900)); d.clip_end = 3000
    d.ortho_scale = max(320, 768 * math.cos(t)); d.sensor_fit = 'VERTICAL'
    sc.render.pixel_aspect_x = 1; sc.render.pixel_aspect_y = 1
def area(name, loc, size, energy, c=(1, 1, 1), at=None):
    d = bpy.data.lights.new(name, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = size; d.energy = 0; d['on'] = energy; d.color = c; d['name'] = name
    o = obj(name, d, None, loc); o.rotation_euler = (Vector(at or V(160, 320)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
def world(v, c=(1, 1, 1)):
    w = bpy.data.worlds.get('w') or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*c, 1); w.node_tree.nodes['Background'].inputs[1].default_value = v
def shoot(path, lights=(), lamps=(), amb=0.0):
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.data.energy = o.data['on'] if (o.data['name'] in lights or o.data['name'] in lamps) else 0.0
    for k, (m, on) in LAMPS.items(): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = on if k in lamps else 0.0
    world(amb); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
