"""Small things that are drawn: the chasers' truck, a cow, a can of petrol, a tumbleweed. Each light of field.py by itself, from a little above, over nothing."""
import bpy, addon_utils, math, os, random
from mathutils import Vector, noise
addon_utils.enable('cycles')
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
bpy.ops.wm.read_factory_settings(use_empty=True); addon_utils.enable('cycles'); sc = bpy.context.scene; col = sc.collection
def mat(n, c, rough=.5, metal=0, coat=0, spots=None):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    return m
G = []
def add(o, m, smooth=True):
    o.data.materials.append(m); G.append(o)
    if smooth: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o
def box(c, s, m, bv=.05, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False)
    b = o.modifiers.new('b', 'BEVEL'); b.width = bv; b.segments = 3; return add(o, m, False)
def ball(c, s, m, rot=(0, 0, 0)): bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=c, rotation=rot, segments=32, ring_count=18); o = bpy.context.object; o.scale = s; return add(o, m)
def cyl(a, b, r, m, r2=None):
    a, b = Vector(a), Vector(b); bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2 if r2 is not None else r, depth=(b - a).length, location=(a + b) / 2, rotation=(b - a).to_track_quat('Z', 'Y').to_euler(), vertices=24); return add(bpy.context.object, m)
def truck():
    w, d, g, r, t, y = mat('white', (.80, .80, .78), .3, 0, 1), mat('dark', (.02, .02, .025), .4), mat('glass', (.03, .05, .07), .08), mat('red', (.75, .02, .02), .3), mat('tyre', (.015, .015, .015), .9), mat('yel', (.95, .62, .05), .4)
    box((0, 0, .85), (1.9, 4.9, .75), w, .10); box((0, .75, 1.55), (1.66, 1.9, .75), w, .16); box((0, -.23, 1.58), (1.40, .05, .50), g, .02)
    box((0, -1.35, 1.24), (1.62, 2.1, .08), d, .02); box((0, -2.47, .92), (1.55, .04, .42), w, .02); box((0, -2.50, .50), (1.9, .12, .16), d, .03)
    for s in (-1, 1): box((s * .82, -2.47, .98), (.20, .06, .40), r, .02); cyl((s * .98, -1.5, .40), (s * .70, -1.5, .40), .42, t); cyl((s * .98, 1.5, .40), (s * .70, 1.5, .40), .42, t)
    box((0, .75, 1.98), (1.3, .35, .10), y, .03); cyl((.45, .3, 1.95), (.45, .3, 2.65), .035, d); ball((.45, .3, 2.68), (.17, .17, .12), w); cyl((-.5, .2, 1.95), (-.5, .2, 2.45), .03, d); box((0, -2.50, .95), (.95, .03, .20), y, .01)
def cow():
    b, w, k = mat('hide', (.88, .86, .80), .8), mat('face', (.90, .88, .82), .8), mat('hoof', (.04, .03, .03), .7)
    p = mat('patch', (.012, .011, .012), .7); ball((-.42, -.10, 1.16), (.33, .31, .30), p); ball((.40, -.10, 1.12), (.30, .30, .33), p); ball((-1.20, -.04, 1.50), (.16, .16, .14), p)
    ball((0, 0, 1.02), (.92, .36, .42), b); ball((-.55, 0, 1.08), (.42, .35, .40), b); ball((.62, 0, 1.05), (.36, .33, .40), b); ball((0, 0, .74), (.62, .24, .16), w)
    cyl((-.80, 0, 1.12), (-1.16, 0, 1.42), .24, b, .17); ball((-1.30, -.03, 1.42), (.27, .15, .17), w, (0, .5, 0)); ball((-1.52, -.03, 1.30), (.11, .11, .10), mat('nose', (.55, .33, .28), .6))
    for s in (-1, 1): ball((-1.16, s * .22, 1.52), (.05, .15, .07), b); cyl((-1.18, s * .10, 1.57), (-1.20, s * .24, 1.72), .035, w, .01)
    for x in (-.60, .66):
        for s in (-1, 1): cyl((x, s * .20, .80), (x + .03, s * .20, .12), .105, b, .062); cyl((x + .03, s * .20, .34), (x + .03, s * .20, .10), .066, w); cyl((x + .03, s * .20, .11), (x + .03, s * .20, 0), .075, k)
    cyl((.94, 0, 1.25), (1.08, 0, .60), .03, b); ball((1.09, 0, .52), (.06, .06, .13), w)
def can():
    r, d = mat('can', (.80, .03, .02), .3, 0, .8), mat('cap', (.95, .70, .08), .4)
    box((0, 0, .52), (.86, .36, .96), r, .08); 
    for s in (-1, 1): box((0, -.19, .52), (.95, .03, .10), mat('rib%d' % s, (.55, .01, .01), .4), .02, (0, s * .78, 0))
    box((.05, 0, 1.12), (.50, .10, .09), r, .03); 
    for x in (-.18, .28): box((x, 0, 1.05), (.08, .10, .14), r, .02)
    cyl((-.34, 0, .98), (-.46, 0, 1.24), .10, d)
def weed():
    m = mat('weed', (.95, .80, .48), .9); m2 = mat('weed2', (.42, .28, .12), .9); q = random.Random(5)
    for k in range(70):
        c = bpy.data.curves.new('w', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .022; s = c.splines.new('POLY'); n = 14; s.points.add(n - 1); a = Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1))).normalized(); b = a.cross(Vector((q.gauss(0, 1), q.gauss(0, 1), q.gauss(0, 1)))).normalized(); R = q.uniform(.45, 1)
        for i, p in enumerate(s.points): t = i / n * q.uniform(1.8, 2.6); v = (a * math.cos(t) + b * math.sin(t)) * R; v += Vector((q.gauss(0, .05), q.gauss(0, .05), q.gauss(0, .05))); p.co = (*v, 1)
        o = bpy.data.objects.new('w', c); col.objects.link(o); c.materials.append(m if k % 3 else m2); G.append(o)
d = bpy.data.cameras.new('cam'); d.type = 'ORTHO'; cam = bpy.data.objects.new('cam', d); col.objects.link(cam); sc.camera = cam; el = math.radians(15)
r = sc.render; r.engine = 'CYCLES'; r.film_transparent = True; r.resolution_x = r.resolution_y = 192; sc.view_settings.view_transform = 'Raw'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.color_mode = 'RGBA'
def sun(n, to, a): l = bpy.data.lights.new(n, 'SUN'); l.angle = math.radians(a); o = bpy.data.objects.new(n, l); col.objects.link(o); o.rotation_euler = Vector(to).to_track_quat('Z', 'Y').to_euler(); return l
L = dict(low=sun('low', (-.90, -.45, .30), 3), high=sun('high', (-.70, -.60, .62), 2), back=sun('back', (.25, .85, .50), 30)); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1)
def shoot(name, z, size, turn=0):
    e = bpy.data.objects.new('e', None); col.objects.link(e)
    for o in G: o.parent = e
    e.rotation_euler = (0, turn, 0); d.ortho_scale = size; cam.location = (0, -30 * math.cos(el), z + 30 * math.sin(el)); cam.rotation_euler = (math.pi / 2 - el, 0, 0)
    for k in ('low', 'high', 'back', 'sky'):
        for n, l in L.items(): l.energy = 3.14 if n == k else 0
        bg.inputs[1].default_value = 1.0 if k == 'sky' else 0; r.filepath = P + 'th_%s_%s.exr' % (name, k); bpy.ops.render.render(write_still=True)
def wipe():
    for o in list(G): bpy.data.objects.remove(o)
    G.clear()
for n, f, z, s in (('van', truck, 1.25, 3.1), ('cow', cow, .85, 3.1), ('can', can, .60, 1.5)): f(); shoot(n, z, s); wipe()
weed()
for k in range(4): shoot('weed%d' % k, 0, 2.5, k * math.pi / 8)
print('things done')
