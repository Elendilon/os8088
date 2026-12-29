"""Everything printed: caps, plastics, target faces, cards, and the ink on the playfield."""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = os.environ.get('STORM_WORK', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'work')) + '/'
os.makedirs(P + 'tex', exist_ok=True)
F = lambda n, s: ImageFont.truetype(P + 'fonts/' + dict(anton='Anton-Regula', bowl='BowlbyOne-Re', race='RacingSansOn')[n] + '.ttf', int(s))     # noqa: E731
BOLT = [(0.35, -1.3), (-0.62, 0.15), (-0.05, 0.15), (-0.35, 1.3), (0.66, -0.25), (0.08, -0.25)]

def cap(name, c1, c2, word):
    n = 512; im = Image.new('RGB', (n, n), c1); d = ImageDraw.Draw(im); m = n / 2
    for k in range(16):
        a = 2 * math.pi * k / 16; b = math.pi / 16
        d.polygon([(m, m), (m + 400 * math.cos(a - b / 1.0), m + 400 * math.sin(a - b)), (m + 400 * math.cos(a + b), m + 400 * math.sin(a + b))], fill=c1 if k % 2 else c2)
    d.ellipse([m - 150, m - 150, m + 150, m + 150], fill=(20, 22, 40)); d.ellipse([m - 138, m - 138, m + 138, m + 138], fill=(250, 244, 226))
    d.polygon([(m + 92 * x, m + 92 * y) for x, y in BOLT], fill=(20, 22, 40)); d.polygon([(m + 78 * x, m + 78 * y) for x, y in BOLT], fill=c2)
    d.ellipse([m - 226, m - 226, m + 226, m + 226], outline=(20, 22, 40), width=12)
    im.filter(ImageFilter.GaussianBlur(1)).save(P + 'tex/%s.png' % name)

def sling(name, art, flip):
    """The storm itself, printed on the plastic, with a bolt."""
    im = art.crop((250, 640, 700, 1090)).resize((512, 512)); d = ImageDraw.Draw(im)
    im = Image.blend(im, Image.new('RGB', im.size, (40, 20, 90)), 0.35); d = ImageDraw.Draw(im)
    x = 170 if not flip else 342
    for w, c in ((26, (18, 16, 44)), (12, (255, 214, 60))):
        d.polygon([(x + (150 + w) * u, 250 + (150 + w) * v) for u, v in BOLT], fill=c)
    im.save(P + 'tex/%s.png' % name)

def face(name, word, c):
    im = Image.new('RGB', (128, 256), c); d = ImageDraw.Draw(im); f = F('anton', 110); b = d.textbbox((0, 0), word, font=f)
    d.rectangle([4, 4, 123, 251], outline=(255, 250, 235), width=8)
    d.text((64 - (b[0] + b[2]) / 2, 128 - (b[1] + b[3]) / 2), word, font=f, fill=(255, 250, 235)); im.save(P + 'tex/%s.png' % name)

def card(name, lines, w=360, h=200, title=None):
    im = Image.new('RGB', (w * 2, h * 2), (244, 238, 220)); d = ImageDraw.Draw(im); d.rectangle([10, 10, w * 2 - 11, h * 2 - 11], outline=(150, 30, 26), width=8)
    y = 34
    for t, s, c in lines:
        f = F('anton', s * 2); b = d.textbbox((0, 0), t, font=f); d.text((w - (b[0] + b[2]) / 2, y - b[1]), t, font=f, fill=c); y += b[3] - b[1] + 24
    im.save(P + 'tex/%s.png' % name)

def ink(L, W=960, H=2304, K=3):
    """The ink on the playfield: RGBA. Black keylines and white lettering round what is set in it."""
    im = Image.new('RGBA', (W * 2, H * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im); Z = K * 2; q = lambda p: (p[0] * Z, p[1] * 1.2 * Z)      # noqa: E731
    for pts, w in L['key']:                                          # keylines: white outside, black inside
        p = [q(a) for a in pts]; cx = sum(a[0] for a in p) / len(p); cy = sum(a[1] for a in p) / len(p)
        for g, c in ((2.6, (246, 240, 224, 255)), (1.5, (14, 14, 26, 255))):
            e = [(a[0] + (a[0] - cx) / max(1, math.hypot(a[0] - cx, a[1] - cy)) * g * Z, a[1] + (a[1] - cy) / max(1, math.hypot(a[0] - cx, a[1] - cy)) * g * Z) for a in p]
            d.polygon(e, fill=c)
    for t in L['text']:
        s, x, y, size, c = t[:5]; f = F(t[5] if len(t) > 5 else 'anton', size * Z); b = d.textbbox((0, 0), s, font=f); X, Y = x * Z - (b[0] + b[2]) / 2, y * 1.2 * Z - (b[1] + b[3]) / 2
        d.text((X, Y), s, font=f, fill=c, stroke_width=int(0.9 * Z), stroke_fill=(12, 12, 24, 255))
    for pts, w, c in L['line']: d.line([q(a) for a in pts], fill=c, width=int(w * Z), joint='curve')
    return im.resize((W, H), Image.LANCZOS)
