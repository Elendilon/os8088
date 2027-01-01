"""The flippers, five poses each, in the table's own light: key, fill and bulbs, with their coverage."""
import sys, os, math
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from table import *                                                    # noqa: F403
import layout as LY
TP = P + 't_' + LY.NAME + '/'; os.makedirs(TP, exist_ok=True)
SC = 3
area('key', (-420, -260, 520), (260, 420), 5.2e6, (1.0, 0.86, 0.70)); area('fill', (160, -300, 900), (700, 1100), 7.0e6, (0.86, 0.92, 1.0)); area('rim', (560, 120, 380), (120, 700), 2.2e6, (0.75, 0.85, 1.0))
area('strip', (90, -420, 300), (12, 900), 5.0e5)
for i, (x, l) in enumerate(LY.GI): bulb((x, l), 10, (1.0, 0.70, 0.40), 'gi', 1100)
for o in bpy.data.objects:
    if o.name in ('fill', 'key'): o.visible_glossy = False
setup(320 * SC, int(round(768 * math.cos(math.radians(TILT)) * SC)), 48)
sc.render.film_transparent = True; sc.render.use_border = True; sc.render.use_crop_to_border = True
ivory = mat('ivory', (0.86, 0.82, 0.72), 0, 0.22, coat=0.7)
def flipper(piv, deg, L, r0=6.6, r1=4.2):
    a = math.radians(deg); X, Y = piv[0], piv[1] * A; tx, ty = X + L * math.cos(a), Y + L * math.sin(a)
    def outline(g):
        p = []; d = math.atan2(ty - Y, tx - X); k = math.asin((r0 - r1) / L)
        for i in range(17): t = d + math.pi / 2 - k + (math.pi + 2 * k) * i / 16; p.append((X + (r0 + g) * math.cos(t), (Y + (r0 + g) * math.sin(t)) / A))
        for i in range(17): t = d - math.pi / 2 + k + (math.pi - 2 * k) * i / 16; p.append((tx + (r1 + g) * math.cos(t), (ty + (r1 + g) * math.sin(t)) / A))
        return p
    os_ = [prism('rub', outline(0), 4, 13, rubber_r, 1.2), prism('top', outline(-1.6), 13, 17, ivory, 1.2)]
    n = len(bpy.data.objects); lathe('pin', [(0.1, 19.2), (2.4, 18.8), (3.0, 17.2), (3.0, 16.8)], piv, chrome, 0, 28); os_ += list(bpy.data.objects)[n:]
    return os_
hh = 768 * math.cos(math.radians(TILT))
box = {}
for f, dz in [(f, q.z) for q in LY.PARTS for f in q.FLIPPERS]:
    x, l = f['piv']; l = l - dz * math.tan(math.radians(TILT)) / A; x0, x1 = (x - 12, x + 52) if f['rest'] < 90 else (x - 52, x + 12); y0, y1 = l - 36, l + 28
    x0, x1, y0, y1 = [int(round(v / 4) * 4) for v in (x0, x1, y0, y1)]
    sc.render.border_min_x, sc.render.border_max_x = x0 / 320, x1 / 320; sc.render.border_min_y, sc.render.border_max_y = 1 - y1 / 640, 1 - y0 / 640
    for k in range(5):
        keep = set(bpy.data.objects); flipper(f['piv'], f['rest'] + (f['up'] - f['rest']) * k / 4, f['len'])
        for o in set(bpy.data.objects) - keep: o.location.z += dz
        for g, li, am in (('key', ('key', 'strip'), 0), ('fill', ('fill', 'rim', 'strip'), 0.05), ('gi', ('gi',), 0)): shoot(TP + 'fl_%s%d_%s.exr' % (f['key'], k, g), li, amb=am)
        for o in set(bpy.data.objects) - keep: bpy.data.objects.remove(o)
    box[f['key']] = [x0, y0, x1, y1]
import json; json.dump(box, open(TP + 'box.json', 'w')); print('flips', box)
