#!/usr/bin/env python3
"""sketch.py NAME out.png : a layout as lines, twice size, in two seconds. Floor white, deck blue and its things cyan, rails orange (thick: a ramp; thin: wires). The storm and the field are where the picture has them."""
import json, subprocess, sys, os
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); n, out = sys.argv[1], sys.argv[2]; j = json.loads(subprocess.check_output(['node', H + '/export.js', n]))[n]; Z = 3
im = Image.new('RGB', (320 * Z, int(640 * 1.2 * Z)), (20, 22, 34)); d = ImageDraw.Draw(im); P = lambda q: (q[0] * Z, q[1] * 1.2 * Z)                # noqa: E731
d.rectangle([0, P((0, 372))[1], 960, 2400], fill=(70, 48, 20)); d.ellipse([*P((52, 205)), *P((250, 345))], fill=(58, 50, 66))
if j.get('house'): d.polygon([P(q) for q in j['house']['outline']], fill=(120, 80, 50))
if j.get('road'): d.polygon([P((170, 380)), P((174, 380)), P((290, 640)), P((150, 640))], fill=(50, 38, 38))
for q in j.get('decks', []): d.polygon([P(p) for p in q], fill=(38, 62, 110), outline=(120, 170, 255))
def part(a, c):
    for g in a.get('outer', []) + a['guides'] + a['dividers'] + ([a['lane']] if a.get('lane') else []): d.line([P(p) for p in g], fill=c, width=6)
    for b in a['bands']: d.line([P(p) for p in b + b[:1]], fill=(230, 230, 230), width=8)
    for s in a['slings']: d.polygon([P(p) for p in s], outline=c, fill=(90, 90, 100))
    for p in a['posts']: x, y = P(p); d.ellipse([x - 12, y - 12, x + 12, y + 12], outline=(255, 120, 120), width=3)
    for b in a['bumpers']: x, y = P(b); d.ellipse([x - 48, y - 48, x + 48, y + 48], outline=tuple(int(70 + 185 * v) for v in b[4]), width=6)
    for b in a['banks']:
        for k in range(len(b['word'])): f = lambda t: P([b['a'][i] + (b['b'][i] - b['a'][i]) * t for i in (0, 1)]); m = len(b['word']); d.line([f((k + .08) / m), f((k + .92) / m)], fill=(255, 190, 40), width=12)       # noqa: E731
    for s in a['standups']: d.line([P((s[1], s[2] - 8)), P((s[1], s[2] + 8))], fill=(255, 240, 120), width=9)
    for h in a['holes']: x, y = P(h); d.ellipse([x - 27, y - 27, x + 27, y + 27], fill=(0, 0, 0), outline=(200, 200, 200), width=3)
    for s in a['spinners']: x, y = P(s); d.rectangle([x - 36, y - 6, x + 36, y + 6], fill=(230, 50, 50))
    for _, p, k in a['inserts']: d.polygon([P(q) for q in p], outline=tuple(int(255 * v) for v in k))
    for t, x, y, _ in a['text']: d.text((x * Z - 3 * len(t), y * 1.2 * Z - 5), t, fill=(200, 200, 200))
    import math
    for f in a['flippers']: x, y = P(f['piv']); r = math.radians(f['rest']); d.line([x, y, x + f['len'] * Z * math.cos(r), y + f['len'] * Z * math.sin(r)], fill=(255, 255, 255), width=24)
part(j, (190, 196, 206))
for x, y in j['displays']: d.rectangle([*P((x, y)), *P((x + 128, y + 48))], fill=(0, 0, 0), outline=(255, 170, 40), width=3)
if j.get('up'): part(j['up'], (110, 235, 255))
for r in j.get('rails', []):
    for i in range(1, len(r['pts'])): d.line([P(r['pts'][i - 1]), P(r['pts'][i])], fill=(255, 150, 40), width=10 if i > r['wire'] and False or i <= r['wire'] else 4)
im.resize((640, 1536), Image.LANCZOS).save(out)
