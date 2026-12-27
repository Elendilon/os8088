#!/usr/bin/env python3
"""EIGHT WAYS' ball: the page's beach ball as the engine rolls it, on the three cards. SBALL.md is what was seen and measured.

    python3 sball.py            # out/ew-ball-beach.json, the sheets and the rolling GIFs; the checks (about 40 s; the same bytes each run)
    python3 sball.py --check    # the checks alone, of the file as it is

It IMPORTS the ball studies and changes nothing in them: ../../ball/ffball.py for the box, the sphere, the 128 pole directions and the blur's box;
../../k640/ball/kball.py for the JSON's form. tools/ffesc.py names a file of this form as its BALL.

THE ENGINE KEEPS A POLE AND NO SPIN. A picture is chosen by where one end of the ball's axis points, so how the panels lie round that end is
settled here, once a pole, and no choice of it can be smooth everywhere. Panel 0 lies TOWARD THE RIGHT-HAND EDGE of the picture (`lie`): then a ball that
rolls up or down, whatever it began as, turns as a real one does, and one that rolls across is wrong only as its pole passes the left or right edge.
"""
import base64
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SURF = os.path.dirname(HERE)
PLAN = os.path.dirname(SURF)
ROOT = os.path.abspath(os.path.join(PLAN, "../../.."))
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(PLAN, "k640/ball"), os.path.join(PLAN, "ball"), os.path.join(PLAN, "esc/ball")]
import kball as B  # noqa: E402
import eball as E  # noqa: E402  (its streaks and its tidying)

F = B.F
OUT = os.path.join(HERE, "out")
NAME = "ew-ball-beach.json"
WHITE, RED, YELLOW, BLUE = range(4)                              # a panel's colour; on the VGA its four entries are 64 + 4 * it, as out/eightways.json has them
RIM = 12                                                         # the VGA's dark rim: the blue's shadow, a navy
PANELS = (WHITE, RED, WHITE, BLUE, WHITE, YELLOW)                # the page's order (../play/play.src.html, `ball`)
CAP = math.cos(math.radians(21.5))                               # ...and its caps, white both


def table():
    with open(os.path.join(SURF, "out/eightways.json")) as f:
        return json.load(f)


def unit(p):
    p = np.array(p, float)
    return p / np.linalg.norm(p)


def lie(p):
    """(e, f): where the first panel's edge lies round the pole p, and a quarter turn on."""
    e = np.array([1.0, 0, 0]) - p * p[0]
    n = np.linalg.norm(e)
    e = e / n if n > 1e-6 else np.array([0, 1.0, 0])
    return e, np.cross(p, e)


def panel_of(n, p, panels, cap, turn=0.5):
    """The panel at each normal of a ball whose pole is p."""
    e, f = lie(p)
    k = len(panels)
    a = (np.arctan2(n @ f, n @ e) / (2 * math.pi) + turn / k) % 1.0
    m = np.array(panels)[np.minimum((a * k).astype(int), k - 1)]
    return np.where(np.abs(n @ p) > cap, WHITE, m) if cap else m



# ----------------------------------------------------------------------------------------------------------------- the cards --
SUN = np.array([-.42, -.62, .66])                                # the page's light, and its four steps
N, L = 0, 4                                                      # the Hercules's tones: black, and solid


class Beach:
    """The ball as each card draws it. One set of panels; what the third colour is, and the rings, are the card's.

    VGA    a panel's colour in four shades, a navy rim.
    CGA    from the edge in: a WHITE line, a NAVY one, the panels: white, red, navy and cyan (the background, 0, is the navy).
    HERC   the same lines in white and black; white panels, the red and the blue black, and the yellow one dot in four."""
    name, title, no = "beach", "THE BEACH BALL", 1
    spark = (1, 2, 3)                                            # (the form has one; no table but 640K shows it)
    cga = dict(rings=(.88, .70), line=3, dark=0, face=(3, 2, 1, 0))
    herc = dict(rings=(.91, .78), line=L, dark=N, face=(L, N, 1, N))

    def __init__(self):
        d = table()
        self.table = d
        self.pal = np.frombuffer(base64.b64decode(d["pal"]), np.uint8).reshape(-1, 3)[64:80].copy()
        self.pals = {"vga": self.pal}

    # -- one picture ------------------------------------------------------------------------------
    def share(self, geo, p):
        return geo.area(panel_of(geo.n, p, PANELS, CAP), 4)

    def paint(self, geo, m, card, rim):
        """m: a panel a pixel, -1 where the table shows. rim: which pixels are its edge."""
        k = np.maximum(m, 0)
        if card == "vga":
            o = k * 4 + np.digitize(geo.pn @ SUN, [.05, .42, .9])
            o = np.where(rim, RIM, o)
        else:
            c = getattr(self, card)
            r = np.hypot(geo.pn[..., 0], geo.pn[..., 1])
            t = np.array(c["face"])[k]
            t = np.where(r > c["rings"][1], c["dark"], t)
            t = np.where((r > c["rings"][0]) | geo.ring, c["line"], t)
            yy, xx = np.mgrid[0:geo.H, 0:geo.W]
            o = t if card == "cga" else F.herc_levels(geo.H, geo.W)[t, yy, xx]
        return np.where(m >= 0, o, 255).astype(np.uint8)

    def frame(self, geo, p, card="vga"):
        m = E.tidy(np.where(geo.mask, self.share(geo, p).argmax(-1), -1), geo)
        return self.paint(geo, m, card, geo.ring)

    # -- too fast to see it turn --------------------------------------------------------------------
    def blurs(self, card="vga", **kw):
        """Eight ways, three of each: the panels drawn out along the way it goes, each of the three leaning to another side of it."""
        out = []
        for k in range(F.NBLUR):
            geo, d = F.blur_geo(k, **kw)
            lead = geo.pn[..., 0] * d[0] + geo.pn[..., 1] * d[1] > -.1
            each = [self.share(geo, unit((d[0] * math.cos(t), d[1] * math.cos(t), math.sin(t)))) for t in (np.arange(36) + .5) * 2 * math.pi / 36]
            fr = []
            for v in range(F.NVAR):
                w = [1 + .75 * math.cos(2 * math.pi * ((j + .5) / 36 - .25 - v / F.NVAR)) for j in range(36)]
                m = E.streaks(geo, d, sum(a * b for a, b in zip(w, each)), v)
                fr.append(self.paint(geo, m, card, geo.ring & lead))
            out.append((geo, fr))
        return out

    # -- its colours ----------------------------------------------------------------------------------
    def glow(self):
        """Struck, it lights and cools in a third of a second, by palette alone: every entry on its way to white, but the rim to the sea's blue."""
        enc = lambda q: base64.b64encode(np.array(q, np.uint8).tobytes()).decode()                         # noqa: E731
        to = np.full((16, 3), 255.0)
        to[RIM] = (40, 120, 215)
        fl = [enc(np.round(self.pal + (to - self.pal) * .42 * f)) for f in (1, 1, .72, .48, .28, .12)]
        return dict(start=64, n=16, states=dict(vga=dict(idle=dict(ms=1000, frames=[enc(self.pal)]), flare=dict(ms=57.14, frames=fl))))


class Ball(E.Ball):
    """(ffball.Ball's machine, over these pictures)"""
    def __init__(self, skin):
        self.skin, self.tech = skin, "A"
        self.geo, self.hgeo = F.Geo(F.BW, F.BH, F.BR, F.ASPECT), F.Geo(F.HW, F.HH, F.HR, F.HASPECT)
        self.poles = F.fib_poles(F.NPOLE)
        self.frames = [skin.frame(self.geo, p) for p in self.poles]
        self.cframes = [skin.frame(self.geo, p, "cga") for p in self.poles]
        self.hframes = [skin.frame(self.hgeo, p, "herc") for p in self.poles]
        bl, hb = skin.blurs(), skin.blurs("herc", W=F.HBW, H=F.HBH, R=F.HR, aspect=F.HASPECT, e=2 * F.BLUR_E, hh=F.HH / 2)
        self.bgeo, self.blur, self.cblur = [g for g, _ in bl], [f for _, f in bl], [f for _, f in skin.blurs("cga")]
        self.hblur = [f for _, f in hb]
        self.bhot = [(int(g.centre[0]), int(g.centre[1])) for g in self.bgeo]
        self.hbhot = [(int(g.centre[0]), int(g.centre[1])) for g, _ in hb]
        self.reset()


CGA = np.array([(0, 0, 170), (85, 255, 255), (255, 85, 85), (255, 255, 255)], np.uint8)       # ../cards/scards.py SETS, the day's
HERC = np.array([(12, 10, 8), (255, 190, 96)], np.uint8)


def write_json(ball):
    s = ball.skin
    B.out_json(ball, OUT, NAME, dict(glow=s.glow()))
    p = os.path.join(OUT, NAME)
    with open(p) as f:
        d = json.load(f)
    d["cga"]["pal"] = CGA.tolist()
    with open(p, "w") as f:
        json.dump(d, f, separators=(",", ":"))


# ------------------------------------------------------------------------------------------------------------ the engine's own reading --
def chunks():
    """tools/fftable.py's own chunk of the file for each card, read as tools/ffesc.py reads its BALL -> {card: (bytes, its boxes)}."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import ffk640 as K
    T = K.F
    d = json.load(open(os.path.join(OUT, NAME)))
    d["blob"] = lambda b: T.os88lz.lz4_decompress(base64.b64decode(b["z"]), b["n"], tail=False)
    keep = K.ball_, T.ball_pixels
    try:
        K.ball_ = lambda: d
        T.ball_pixels = K.ball_pixels
        out = {}
        for c in T.CARDS:
            b = T.ball_chunk(c)
            out[c] = b, T.ball_boxes(c, b)
        return d, T, out
    finally:
        K.ball_, T.ball_pixels = keep


def check():
    d, T, out = chunks()
    bad = []
    if (d["w"], d["h"], d["bw"], d["bh"], d["n"], len(d["poles"])) != (16, 13, 20, 16, T.A["FFB_NROLL"], T.A["FFB_NROLL"]):
        bad.append("not the engine's box or its count of poles")
    t = np.frombuffer(base64.b64decode(table()["pal"]), np.uint8)[192:240]
    if bytes(v for c in d["pals"]["vga"] for v in c) != t.tobytes():
        bad.append("its sixteen colours are not entries 64 to 79 of out/eightways.json")
    ref = json.load(open(os.path.join(PLAN, "esc/ball/out/esc-ball-earthshine.json")))
    for a, b in ((d, ref), (d["cga"], ref["cga"]), (d["herc"], ref["herc"])):
        if set(a) - {"blob"} != set(b):
            bad.append("the keys are not ESCAPEMENT's ball's: %s" % (set(a) - {"blob"} ^ set(b)))
    if any(d[k] != ref[k] for k in ("poles", "start", "bhot", "radius")) or d["herc"]["bhot"] != ref["herc"]["bhot"]:
        bad.append("its poles, its start or its blurs' middles are not the others'")
    n, off = np.frombuffer(out["vga"][0][T.A["FFB_HEAD"] + 2:T.A["FFB_HEAD"] + 6], "<u2")
    if np.frombuffer(out["vga"][0][T.A["FFB_HEAD"]:T.A["FFB_HEAD"] + 2], "<u2")[0]:
        bad.append("the VGA's roll is not the disc the engine draws by straight code")
    import ffpack
    print("in memory, and as the table's file packs it (tools/ffpack.py, a ring card's by columns):")
    for c, (b, boxes) in out.items():
        q = T.turned(b, boxes) if c != "vga" or boxes else b
        z = ffpack.pack(T.listed(q)[0])
        z = z[0] if isinstance(z, tuple) else z
        print("  %-5s %6d %6d" % (c, len(b), len(z)))
    print("%d problem(s)" % len(bad), *bad, sep="\n  " if bad else "")
    return not bad


# --------------------------------------------------------------------------------------------------------------- to look at --
PLACES = [(130, 250), (160, 212), (192, 225), (178, 276), (176, 160), (222, 130), (160, 299), (132, 304), (12, 250), (306, 140), (60, 150), (108, 200), (84, 330),
          (200, 352), (160, 392), (246, 250)]                      # ../cards/sbuild.py's BALLS: where a ball was hardest to find
SAY = ["over his eye", "his head", "his head", "his other eye", "cloud", "by the boy", "the board", "the board", "the edge", "the hut", "the pelican", "an arm", "a fin", "the sea", "deep", "cloud"]
HY = 1000 / 640.0


class Plates:
    """The table on the three cards, as rgb, with nothing moving."""
    def __init__(self, skin):
        import zlib
        d = skin.table
        raw = lambda s: np.frombuffer(base64.b64decode(s), np.uint8).reshape(-1, 3)                       # noqa: E731
        idx = np.frombuffer(zlib.decompress(base64.b64decode(d["idx"])), np.uint8).reshape(640, 320)
        rgb = []
        for z, part in (("top", idx[:312]), ("low", idx[312:])):
            p = raw(d["pal"]).copy()
            if z == "low":
                p[48:64] = raw(d["low_art"])[:16]
            for r in d["runs"]:
                if r.get("zone") in (None, z):
                    p[r["start"]:r["start"] + r["n"]] = raw(r["frames"][0])
            rgb.append(p[part])
        self.vga = np.concatenate(rgb)
        rd = lambda c: np.asarray(Image.open(os.path.join(SURF, "cards/out/ew-%s-plate.png" % c)))         # noqa: E731
        self.cga, self.herc = CGA[rd("cga")], HERC[rd("herc").astype(int)]

    def cut(self, ball, card, x, y, w, h, at=None, blur=True, pal=None):
        """w x h world pixels about (x, y), or from `at` (its left and top), the ball at (x, y) in it."""
        sx, sy = (2, HY) if card == "herc" else (1, 1)
        a = getattr(self, card)
        x0, y0 = at or (int(np.clip(round(x) - w // 2, 0, 320 - w)), int(np.clip(round(y) - h // 2, 0, 640 - h)))
        X, Y = x0 * sx, int(round(y0 * sy))
        o = a[Y:Y + int(h * sy), X:X + w * sx].copy()
        f, hx, hy = ball.pick(card, blur)
        B.put(o, f, int(round(x * sx)) - X - hx, int(round(y * sy)) - Y - hy, {"vga": ball.skin.pal if pal is None else pal, "cga": CGA, "herc": HERC}[card])
        return o


def grow(a, k, card):
    """At a tube's shape, k screen pixels a world pixel."""
    return F.mag(a, k / 2, k * 1.2 / HY) if card == "herc" else F.mag(a, k, k * 1.2)


CARDS = ("vga", "cga", "herc")
CALL = dict(vga="VGA", cga="CGA", herc="Hercules")


def places(ball, pl):
    """The sixteen places on each card, a different way up in each, large; and the middle of the table with all of them on it, at two pixels a pixel."""
    k, w, h = 4, 30, 22
    img = B.sheet(80 + 16 * (w * k + 3), 24 + 3 * (int(h * k * 1.2) + 4))
    for i, (x, y) in enumerate(PLACES):
        F.label(img, (80 + i * (w * k + 3), 4), SAY[i])
        for j, c in enumerate(CARDS):
            ball.reset()
            ball.pole = ball.poles[(i * 37 + 5) % 128]
            ball.speed = 0
            ball.blurred = False
            B.paste(img, grow(pl.cut(ball, c, x, y, w, h), k, c), 80 + i * (w * k + 3), 24 + j * (int(h * k * 1.2) + 4))
            F.label(img, (6, 60 + j * (int(h * k * 1.2) + 4)), CALL[c])
    B.save(img, "places.png", OUT)
    img = B.sheet(3 * 484, int(292 * 1.2 * 1.5))
    for j, c in enumerate(CARDS):
        keep = getattr(pl, c)
        a = keep.copy()
        for i, (x, y) in enumerate(PLACES):
            ball.pole = ball.poles[(i * 37 + 5) % 128]
            setattr(pl, c, a)
            o = pl.cut(ball, c, x, y, 320, 292, at=(0, 118))
            Y = int(round(118 * (HY if c == "herc" else 1)))
            a[Y:Y + o.shape[0]] = o
        setattr(pl, c, keep)
        o = Image.fromarray(a[Y:Y + o.shape[0]]).resize((480, int(292 * 1.2 * 1.5)), Image.LANCZOS if c == "herc" else Image.NEAREST)
        B.paste(img, np.asarray(o), j * 484, 0)
    B.save(img, "middle.png", OUT)


def strip(ball, pl):
    """Images running, read left to right, over the places it rolls."""
    n, k, w, h = 14, 5, 22, 17
    rows = [("1 px an image, down", 1, .1, .99, "vga", (150, 200), 0), ("4 px, down, over him", 4, .1, .99, "vga", (150, 190), 0), ("4 px, right, the surface", 4, 1, 0, "vga", (120, 304), 0),
            ("6 px, up, the sea", 6, .2, -.98, "vga", (150, 420), 0), ("8 px, down left, the sky", 8, -.7, .7, "vga", (238, 60), 0), ("12 px, right", 12, 1, 0, "vga", (90, 120), 0),
            ("18 px: blur, right", 18, 1, 0, "vga", (50, 150), 0), ("18 px: blur, down", 18, 0, 1, "vga", (210, 60), 0), ("4 px, STRUCK on\nthe 4th image", 4, .3, -.95, "vga", (150, 300), 3)]
    for c in ("cga", "herc"):
        rows += [("4 px, down, over him:\n" + CALL[c], 4, .1, .99, c, (150, 190), 0), ("4 px, right, the\nsurface: " + CALL[c], 4, 1, 0, c, (120, 304), 0), ("6 px, up, the sea:\n" + CALL[c], 6, .2, -.98, c, (150, 420), 0),
                 ("18 px, right: " + CALL[c], 18, 1, 0, c, (50, 150), 0)]
    cw, ch = w * k + 2, int(h * k * 1.2) + 3
    img = B.sheet(160 + n * cw, 6 + len(rows) * ch)
    flare = [np.frombuffer(base64.b64decode(f), np.uint8).reshape(16, 3) for f in ball.skin.glow()["states"]["vga"]["flare"]["frames"]]
    for j, (say, sp, dx, dy, card, (x, y), hit) in enumerate(rows):
        F.label(img, (6, 30 + j * ch), say)
        ball.reset()
        for i in range(n):
            ball.advance(sp * dx, sp * dy / F.ASPECT)
            x, y = x + sp * dx, y + sp * dy / F.ASPECT
            q = (i - hit) // 2 if hit and i >= hit else 99
            B.paste(img, grow(pl.cut(ball, card, x, y, w, h, pal=flare[q] if q < 6 else None), k, card)[:ch - 3, :cw - 2], 160 + i * cw, 4 + j * ch)
    B.save(img, "strip.png", OUT)


def frames(ball):
    """Every picture there is, on the three cards, on a ground none of them has."""
    ims = []
    for c, fr, bl, w, h, bw, bh in (("vga", ball.frames, ball.blur, 16, 13, 20, 16), ("cga", ball.cframes, ball.cblur, 16, 13, 20, 16), ("herc", ball.hframes, ball.hblur, 32, 21, 40, 26)):
        pal = dict(vga=ball.skin.pal, cga=CGA, herc=HERC)[c]
        rgb = lambda f: np.where((f == 255)[..., None], np.array([96, 100, 104], np.uint8), pal[np.minimum(f, len(pal) - 1)])          # noqa: E731
        cell = lambda f, w, h: np.pad(rgb(f), ((1, h + 1 - f.shape[0]), (1, w + 1 - f.shape[1]), (0, 0)), constant_values=60)          # noqa: E731
        a = np.concatenate([np.concatenate([cell(fr[r * 16 + q], w, h) for q in range(16)], 1) for r in range(8)], 0)
        b = np.concatenate([np.concatenate([cell(bl[r * 4 + q // 3][q % 3], bw, bh) for q in range(12)], 1) for r in range(2)], 0)
        W = max(a.shape[1], b.shape[1])
        o = np.full((a.shape[0] + b.shape[0], W, 3), 60, np.uint8)
        o[:a.shape[0], :a.shape[1]] = a
        o[a.shape[0]:, :b.shape[1]] = b
        ims.append(grow(o, 3, c))
    img = np.full((sum(i.shape[0] + 8 for i in ims), max(i.shape[1] for i in ims), 3), 30, np.uint8)
    y = 0
    for i in ims:
        img[y:y + i.shape[0], :i.shape[1]] = i
        y += i.shape[0] + 8
    Image.fromarray(img).convert("P", palette=Image.ADAPTIVE, colors=32).save(os.path.join(OUT, "frames.png"), optimize=True)


PATH = [(96, 168), (128, 132), (166, 118), (196, 132), (214, 176), (226, 206), (196, 180), (160, 172), (128, 200), (112, 250), (106, 300), (118, 304), (138, 303), (160, 304), (182, 304), (170, 350), (150, 392), (118, 372),
        (108, 340), (112, 306), (140, 250), (150, 200), (120, 164), (96, 168)]
PACE = [6, 5, 4, 7, 9, 12, 5, 6, 9, 11, 3, 1.5, 1.5, 1.5, 14, 8, 6, 5, 6, 12, 9, 6, 6]


def path():
    out = []
    for (x0, y0), (x1, y1), sp in zip(PATH, PATH[1:], PACE):
        n = max(1, int(round(math.hypot(x1 - x0, (y1 - y0) * 1.2) / sp)))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out


def gif(ball, pl, name, cards, k, box):
    """A journey over the table: down through the sky, across the surface, under it and back; 35 images a second. Above it, the ball large at four speeds."""
    pts = path()
    x0, y0, w, h = box
    PW, PH, TH = w * k, int(h * k * 1.2), 100
    wide = PW * len(cards) + 4 * (len(cards) - 1)
    tread = []
    for _ in range(4):
        t = Ball.__new__(Ball)
        t.__dict__.update(ball.__dict__)
        t.reset()
        tread.append(t)
    head = Image.new("RGB", (wide, TH), (22, 96, 118))
    for i, sp in enumerate((2, 4, 8, 18)):
        F.label(head, (20 + i * wide // 4, 82), "%d px an image" % sp, fill=(220, 240, 240))
    head = np.asarray(head)
    ims = []
    for c in range(len(pts)):
        o = np.zeros((TH + PH, wide, 3), np.uint8)
        o[:TH] = head
        for i, sp in enumerate((2, 4, 8, 18)):
            card = cards[i * len(cards) // 4]
            tread[i].advance(sp * .5, sp * .87 / F.ASPECT)
            f, hx, hy = tread[i].pick(card)
            m = (2.5, 3 * 1.2 * 5 / 3 / HY) if card == "herc" else (5, 6)
            f = F.mag(f, *m)
            B.put(o, f, 60 + i * wide // 4 - int(hx * m[0]), 42 - int(hy * m[1]), dict(vga=ball.skin.pal, cga=CGA, herc=HERC)[card])
        ims.append(o)
    for j, card in enumerate(cards):
        ball.reset()
        for t, (x, y) in enumerate(pts):
            px, py = pts[t - 1]
            ball.advance(x - px, y - py)
            a = grow(pl.cut(ball, card, x, y, w, h, at=(x0, y0)), k, card)[:PH, :PW]
            ims[t][TH:TH + a.shape[0], j * (PW + 4):j * (PW + 4) + a.shape[1]] = a
    code = [i[..., 0].astype(int) << 16 | i[..., 1].astype(int) << 8 | i[..., 2] for i in ims]
    use, n = np.unique(np.concatenate([np.unique(c) for c in code]), return_counts=True)
    keep = np.sort(use[np.argsort(-n, kind="stable")][:255])
    rgb = lambda v: np.stack([v >> 16, v >> 8 & 255, v & 255], -1)                                        # noqa: E731
    near = ((rgb(use)[:, None] - rgb(keep)[None]) ** 2).sum(-1).argmin(1)
    pal = np.zeros((256, 3), np.uint8)
    pal[:len(keep)] = rgb(keep)
    film, last = [], None
    for c in code:
        a = near[np.searchsorted(use, c)].astype(np.uint8)
        im = Image.fromarray(a if last is None else np.where(a == last, 255, a).astype(np.uint8), "P")
        last = a
        im.putpalette(pal.reshape(-1).tolist())
        film.append(im)
    film[0].save(os.path.join(OUT, name), save_all=True, append_images=film[1:], loop=0, duration=[20 if i % 7 == 6 else 30 for i in range(len(film))], optimize=False, disposal=1, transparency=255)


def measure(ball, pl):
    """How much of the ball is unlike what lies under it, at its worst place, and how it rolls (../../k640/ball/kball3.py's own words for that)."""
    for c, fr in (("vga", ball.frames), ("cga", ball.cframes), ("herc", ball.hframes)):
        sx, sy = (2, HY) if c == "herc" else (1, 1)
        pal = dict(vga=ball.skin.pal, cga=CGA, herc=HERC)[c].astype(float)
        a, worst = getattr(pl, c).astype(float), []
        for x, y in PLACES:
            h, w = fr[0].shape
            X, Y = int(np.clip(round(x * sx) - w // 2, 0, 320 * sx - w)), int(round(y * sy)) - h // 2
            g = a[Y:Y + h, X:X + w]
            worst.append(np.percentile([(np.abs(pal[f[f != 255]] - g[f != 255]).sum(-1) > 90).mean() for f in fr], 5))
        k = int(np.argmin(worst))
        print("  %-8s of its pixels plainly unlike those under them, in all but a twentieth of its pictures: %.2f at the worst place, %s; %.2f in the mean" % (CALL[c], worst[k], SAY[k], np.mean(worst)))


def main():
    if "--check" not in sys.argv:
        os.makedirs(OUT, exist_ok=True)
        ball = Ball(Beach())
        write_json(ball)
        pl = Plates(ball.skin)
        places(ball, pl)
        strip(ball, pl)
        frames(ball)
        gif(ball, pl, "roll-vga.gif", ("vga",), 2, (30, 90, 220, 330))
        gif(ball, pl, "roll-cards.gif", ("cga", "herc"), 2, (30, 90, 220, 330))
        measure(ball, pl)
    return 0 if check() else 1


if __name__ == "__main__":
    sys.exit(main())
