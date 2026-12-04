#!/usr/bin/env python3
"""protokit - the PROTOTYPE kit for course ideas (the fourteen of 2026-12-04; README.md beside this file).
Host-only; nothing in `make` runs it and it ships nothing.

A prototype is a pen-in (../README.md section 3, step 1) taken one step further than a paper sketch: its
design script lays the course with ../penkit.py's Pen, and this kit

  1. writes a DRAFT course (`<tag>.bbc`, here, in no build: no `guide`, no BZ_COURSES entry),
  2. has the course builder's own picture job (tools/bbedjob.py picture: the play-only compile, about ten
     seconds) draw it in the game's CGA art and the course's palette, and
  3. composes the SHEET (`<tag>.png`): that picture at 2x, the intended route and branches over it, numbered
     beats with their legend, and the facts a pick needs (difficulty, balls, exits, the route's length and the
     time that predicts).

What a sheet is NOT: a checked course.  The draft compiles and its floors, props and art are the engine's, but
no autopilot has run it, no softlock check, no occluder pass and no guide check - a prototype the owner picks
goes on to ../README.md's pipeline (refine, `guide`, the builder).

    python3 <tag>.py            # the draft, the picture, the sheet
    python3 <tag>.py --size     # ...and the DISK estimate on the sheet (a play-only compile: up to a minute)
    python3 protokit.py index   # index.png: every sheet's picture on one page
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, ".."))
from penkit import Pen, DIRV  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
TILES_PER_S = 2.5          # CASTLE's shipped demo: 138 tiles of `way` in 3,027 steps (55 s)
BALLRGB = {"rubber": (255, 96, 150), "steel": (190, 200, 215), "glass": (120, 235, 255)}
OCC_ALLOW = 4600           # bytes: what KEEP's occluder records and masks add to its play-only compile, packed
ROUTE_RGB = (255, 70, 60)
BRANCH_RGBS = [(60, 220, 255), (255, 215, 0), (150, 255, 120)]


def font(size, bold=False):
    try:
        return ImageFont.truetype(BOLD if bold else SANS, size)
    except OSError:
        return ImageFont.load_default()


class Proto(Pen):
    """a Pen that also knows the props the pen-kit never needed, and how to make a sheet"""

    def __init__(self, tag, title, level, hook, balls, palette=None, music=None, medals=(60, 75)):
        """level: 'MEDIUM' or 'HARD'; hook: one line; balls: the balls in the order they are played"""
        Pen.__init__(self, tag, title, "", ground=None)
        self.level, self.hook, self.balls = level, hook, list(balls)
        self.palette, self.music, self.medals = palette, music, medals
        self.uses = set()
        self.beats = []          # (wx, wy, z or None, title, text)
        self.arcs = set()        # indices i of a route (name, i): the leg INTO point i is a flight
        self.exits = []          # (label, hidden)
        self.extra_head = []
        self.size_note = None

    # ---- props the pen-kit lacks --------------------------------------------------------------------
    def half(self, sec, side, x, y, z):
        """a DIAGONAL half tile (SPEC.md 141.24): side up|down|left|right is the half KEPT"""
        self.rooms.append("floor half %s tile %d %d flat %g" % (side, x, y, z))
        self.cells[(x, y)] = (z, z, z, z)
        self.sec[(x, y)] = sec
        self.cutc[(x, y)] = {"up": "down", "down": "up", "left": "right", "right": "left"}[side]

    def windmill(self, x, y, out, vias=(), kind="keep", seed=None, extra=""):
        """a WINDMILL on (x, y): its house is the tube's IN cell (SPEC.md 141.12.6.2)"""
        self.uses |= {"rotor", "tube"}
        self.lines.append("tube %s %d %d %d %d " % ((kind, x, y) + tuple(out)) +
                          " ".join("via %d %d" % v for v in vias) + (" " + extra if extra else ""))
        self.lines.append("prop windmill %d %d" % (x, y) + (" seed %d" % seed if seed else ""))
        self.g("tube", pts=[(x, y)] + list(vias) + [tuple(out)])

    def bumper(self, x, y):
        self.lines.append("prop bumper %d %d" % (x, y))
        self.glyphs.append(("bumper", {"at": (x, y)}))

    def crack(self, x, y, hole=None):
        self.uses.add("glass")
        self.lines.append("prop crack %d %d" % (x, y) + (" hole %s" % hole if hole else ""))
        self.g("crack", at=(x, y))

    def glasstile(self, x, y):
        self.uses.add("glass")
        self.lines.append("prop glass %d %d" % (x, y))

    def membrane(self, x0, y0, x1, y1):
        self.uses.add("spike")
        self.lines.append("prop membrane %d %d %d %d" % (x0, y0, x1, y1))

    def teleport(self, a, to, kind="keep", out=None, extra=""):
        """a = (x, y) or (x0, y0, x1, y1): the pad; to = (x, y)"""
        self.uses.add("tube")
        self.lines.append("teleport %s %s to %d %d" % (kind, " ".join("%d" % v for v in a), to[0], to[1]) +
                          (" out %s" % out if out else "") + (" " + extra if extra else ""))

    def life(self, x, y, once=True):
        self.uses.add("life")
        self.lines.append("prop life %d %d%s" % (x, y, " once" if once else ""))

    def bounce(self, x0, y0, x1, y1):
        self.lines.append("surface bounce rect %d %d %d %d" % (x0, y0, x1, y1))

    def arch(self, x, y, side, guard=False):
        """a water column's EXIT arch (SPEC.md 141.36), on the cell outside the column"""
        self.lines.append("arch %d %d %s%s" % (x, y, side, " guard" if guard else ""))

    def head_line(self, text):
        self.extra_head.append(text)

    # (the pen-kit's own props, with their family named for `uses`)
    def _use(self, fam):
        self.uses.add(fam)

    def blower(self, *a, **k):
        self._use("wind")
        return Pen.blower(self, *a, **k)

    def magnet(self, *a, **k):
        self._use("magnet")
        return Pen.magnet(self, *a, **k)

    def boost(self, *a, **k):
        self._use("boost")
        return Pen.boost(self, *a, **k)

    def plate(self, *a, **k):
        self._use("gate")
        return Pen.plate(self, *a, **k)

    def key(self, *a, **k):
        self._use("gate")
        return Pen.key(self, *a, **k)

    def gate(self, *a, **k):
        self._use("gate")
        return Pen.gate(self, *a, **k)

    def bridge(self, *a, **k):
        self._use("gate")
        return Pen.bridge(self, *a, **k)

    def popspikes(self, *a, **k):
        self._use("spike")
        return Pen.popspikes(self, *a, **k)

    def spikes(self, *a, **k):
        self._use("spike")
        return Pen.spikes(self, *a, **k)

    def seesaw(self, *a, **k):
        self._use("seesaw")
        return Pen.seesaw(self, *a, **k)

    def turntable(self, *a, **k):
        self._use("turntable")
        return Pen.turntable(self, *a, **k)

    def spring(self, *a, **k):
        self._use("spring")
        return Pen.spring(self, *a, **k)

    def tube(self, *a, **k):
        self._use("tube")
        return Pen.tube(self, *a, **k)

    def pickup(self, kind, x, y, extra=""):
        # not Pen.pickup: it hands g() the word `kind` twice and raises
        self._use("pickups")
        self.lines.append("prop %s %d %d%s" % (kind, x, y, " " + extra if extra else ""))
        self.glyphs.append(("pickup", {"at": (x, y), "what": kind}))

    def archway(self, *a, **k):
        self._use("archway")
        return Pen.archway(self, *a, **k)

    def water(self, *a, **k):
        self._use("water")
        return Pen.water(self, *a, **k)

    # ---- the sheet's own marks ----------------------------------------------------------------------
    def beat(self, wx, wy, title, text, z=None):
        """a numbered BEAT of the course: a badge on the picture, a line in the legend"""
        self.beats.append((wx, wy, z, title, text))

    def exit(self, label, hidden=False):
        self.exits.append((label, hidden))

    # ---- the draft course ---------------------------------------------------------------------------
    def extent(self):
        ks = list(self.cells) + list(self.walls)
        d = [x - y for x, y in ks]
        return min(d) - 1, max(d) + 1

    def make_head(self):
        lo, hi = self.extent()
        margin = 7                                     # tiles of void each side (the reach is 3 cells out, a cell 1.5 more)
        width = ((hi - lo + 2 * margin) * 16 + 7) // 8
        width = max(64, (width + 7) // 8 * 8)          # (a multiple of 8 from 64 to 160, SPEC.md 141.10.4.2)
        if width > 128:
            sys.exit("%s: %d tiles across (wx - wy from %d to %d) is %d columns: past 128 (1,024 px, what every "
                     "shipped course but DOWN keeps to)" % (self.tag, hi - lo, lo, hi, width))
        origin = (margin - lo) * 16
        L = ["# PROTOTYPE (docs/plans/bonanza-courses/protos/README.md): %s, \"%s\" - %s." % (self.tag, self.title,
                                                                                         self.level),
             "# %s" % self.hook,
             "# A DRAFT written by protos/%s.py: in no build, not `guide`, never run by the autopilot." % self.tag.lower(),
             "course %s \"%s\"" % (self.tag, self.title),
             "width %d" % width, "origin %d" % origin, "ball %s" % self.balls[0]]
        if self.uses:
            L.append("uses " + " ".join(sorted(self.uses)))
        if self.palette:
            L.append("palette %s" % self.palette)
        L.append("medals %d %d" % self.medals)
        L += ["limit 99", "target 90"] + self.extra_head
        return "\n".join(L) + "\n"

    def write_bbc(self, out):
        self.head = self.make_head()
        held = self.route, self.branches               # (a sheet's route point may carry its own height)
        self.route = [(q[0], q[1]) for q in self.route]
        self.branches = {n: [(q[0], q[1]) for q in r] for n, r in self.branches.items()}
        try:
            self.bbc(out, force=True)
        finally:
            self.route, self.branches = held

    # ---- the picture --------------------------------------------------------------------------------
    def picture(self, bbc, outdir):
        """tools/bbedjob.py picture: -> (the CGA picture, meta) or exits with the compiler's refusal"""
        os.makedirs(outdir, exist_ok=True)
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "bbedjob.py"), "picture", bbc, outdir],
                           capture_output=True, text=True)
        last = {}
        for ln in r.stdout.splitlines():
            try:
                last = json.loads(ln)
            except ValueError:
                pass
        if not last.get("ok"):
            sys.exit("%s: the picture job refused the draft:\n  %s\n%s" % (
                self.tag, last.get("error") or last or r.stdout[-2000:], r.stderr[-3000:]))
        meta = json.load(open(os.path.join(outdir, "meta.json")))
        for w in meta.get("warnings") or []:
            print("  warning: %s" % (w.get("msg") if isinstance(w, dict) else w)[:300])
        return Image.open(os.path.join(outdir, "cga.png")).convert("RGB"), meta

    def measure(self, bbc, out):
        """the DISK estimate: the play-only compile (no occluders, the route search deferred), packed as a part
        is (LZB).  KEEP so compiled packs to 13.3 KB against 18.4 KB shipped: OCC_ALLOW is that difference"""
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        import bbplay as BP
        held, B.PIC_NOPLAN = B.PIC_NOPLAN, True
        try:
            c = BP.compile_play(open(bbc).read(), os.path.basename(bbc))
        finally:
            B.PIC_NOPLAN = held
        json.dump({"lzb": B.packed_len(c.stored, "lzb"), "ram": len(c.cga)}, open(out, "w"))

    def route_tiles(self, r):
        return self.route_len([(q[0], q[1]) for q in r])

    # ---- the sheet ----------------------------------------------------------------------------------
    def sheet(self, pic, meta, out, K=2, SS=2):
        x0, y0 = meta["x0"], meta["y0"]
        bg = pic.getpixel((0, 0))
        mask = pic.point(lambda v: 255).convert("L")
        diff = Image.new("L", pic.size, 0)
        px = pic.load()
        # the content's box: every pixel that is not the ground colour
        xs, ys = [], []
        W, H = pic.size
        for y in range(0, H, 2):
            for x in range(0, W, 2):
                if px[x, y] != bg:
                    xs.append(x)
                    ys.append(y)
        del mask, diff
        cx0, cy0 = max(0, min(xs) - 28), max(0, min(ys) - 40)
        cx1, cy1 = min(W, max(xs) + 30), min(H, max(ys) + 30)
        crop = pic.crop((cx0, cy0, cx1, cy1))
        self._crop = crop
        cw, ch = crop.size
        big = crop.resize((cw * K, ch * K), Image.NEAREST)

        def Q(wx, wy, z):
            return ((x0 + 16 * (wx - wy) - cx0) * K * SS, (8 * (wx + wy) - 8 * z + y0 - cy0) * K * SS)

        ov = Image.new("RGBA", (cw * K * SS, ch * K * SS), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        u = K * SS

        def zof(q, last):
            if len(q) > 2 and q[2] is not None:
                return q[2]
            z = self.zat(q[0], q[1])
            if z is None:
                z = last if last is not None else self.znear(q[0], q[1])
            return z

        def draw_route(r, rgb, key, dashed=False):
            pts, last = [], None
            for q in r:
                last = zof(q, last)
                pts.append(Q(q[0], q[1], last + 0.5))
            for i in range(1, len(pts)):
                a, b = pts[i - 1], pts[i]
                if (key, i) in self.arcs:               # a flight: an arc over the straight leg
                    n, lift = 14, max(26 * u / 2, math.dist(a, b) * 0.28)
                    seg = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n - lift * 4 * (t / n) * (1 - t / n))
                           for t in range(n + 1)]
                    for j in range(0, n, 2):
                        d.line([seg[j], seg[j + 1]], fill=rgb + (255,), width=int(2.2 * u))
                elif dashed:
                    n = max(2, int(math.dist(a, b) / (5 * u)))
                    for j in range(0, n, 2):
                        d.line([(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n),
                                (a[0] + (b[0] - a[0]) * (j + 1) / n, a[1] + (b[1] - a[1]) * (j + 1) / n)],
                               fill=rgb + (255,), width=int(2 * u))
                else:
                    d.line([a, b], fill=(0, 0, 0, 150), width=int(3.4 * u))
                    d.line([a, b], fill=rgb + (255,), width=int(1.8 * u))
            for i in range(2, len(pts), 3):             # direction ticks
                a, b = pts[i - 1], pts[i]
                if (key, i) in self.arcs or math.dist(a, b) < 10 * u:
                    continue
                ang = math.atan2(b[1] - a[1], b[0] - a[0])
                m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                s = 4.2 * u
                d.polygon([(m[0] + s * math.cos(ang), m[1] + s * math.sin(ang)),
                           (m[0] + s * math.cos(ang + 2.5), m[1] + s * math.sin(ang + 2.5)),
                           (m[0] + s * math.cos(ang - 2.5), m[1] + s * math.sin(ang - 2.5))], fill=rgb + (255,),
                          outline=(0, 0, 0, 200))

        for i, (name, r) in enumerate(self.branches.items()):
            draw_route(r, BRANCH_RGBS[i % len(BRANCH_RGBS)], name)
        draw_route(self.route, ROUTE_RGB, "main")

        # the pads' balls, the start, the finishes
        for kind, k in self.glyphs:
            if kind == "pad":
                x, y = k["at"]
                c = Q(x + 0.5, y + 0.5, (self.zat(x + 0.5, y + 0.5) or 0) + 1.6)
                r_ = 5.2 * u
                d.ellipse([c[0] - r_, c[1] - r_, c[0] + r_, c[1] + r_], fill=BALLRGB[k["ball"]] + (255,),
                          outline=(0, 0, 0, 255), width=int(u))
                f = font(int(7.5 * u), True)
                t = k["ball"][0].upper()
                tw = d.textlength(t, font=f)
                d.text((c[0] - tw / 2, c[1] - 4.6 * u), t, font=f, fill=(0, 0, 0, 255))
        if self.start:
            sx, sy = self.start
            c = Q(sx + 0.5, sy + 0.5, (self.zat(sx + 0.5, sy + 0.5) or 0) + 0.5)
            r_ = 4.6 * u
            d.ellipse([c[0] - r_, c[1] - r_, c[0] + r_, c[1] + r_], fill=BALLRGB[self.balls[0]] + (255,),
                      outline=(255, 255, 255, 255), width=int(u))
            self._tag(d, c[0] + 7 * u, c[1] - 5 * u, "START", (255, 255, 255), u)
        gi = 0
        for gx0, gy0, gx1, gy1, gz, ex, hid in self.goals:
            c = Q((gx0 + gx1) / 2, (gy0 + gy1) / 2, gz + 1.2)
            lab = self.exits[gi][0] if gi < len(self.exits) else "FINISH"
            self._tag(d, c[0] + 6 * u, c[1] - 12 * u, lab, (255, 240, 110), u)
            gi += 1
        for kind, k in self.glyphs:
            if kind == "cup":
                x, y = k["at"]
                c = Q(x + 0.5, y + 0.5, (self.zat(x + 0.5, y + 0.5) or 0) + 1.2)
                lab = self.exits[gi][0] if gi < len(self.exits) else "FINISH"
                self._tag(d, c[0] + 6 * u, c[1] - 12 * u, lab, (255, 240, 110), u)
                gi += 1
        # the beats' badges
        fb = font(int(8 * u), True)
        for n, (wx, wy, z, title, text) in enumerate(self.beats, 1):
            zz = z if z is not None else self.znear(wx, wy)
            c = Q(wx, wy, zz + 1.0)
            r_ = 6.6 * u
            d.ellipse([c[0] - r_, c[1] - r_, c[0] + r_, c[1] + r_], fill=(255, 255, 255, 255), outline=(0, 0, 0, 255),
                      width=int(1.2 * u))
            t = str(n)
            tw = d.textlength(t, font=fb)
            d.text((c[0] - tw / 2, c[1] - 5 * u), t, font=fb, fill=(0, 0, 0, 255))
        ov = ov.resize((cw * K, ch * K), Image.LANCZOS)
        big = Image.alpha_composite(big.convert("RGBA"), ov).convert("RGB")

        # ---- the page: a header, the picture, the legend panel ----
        PANEL = 560
        PW, PH = big.size
        f_title, f_sub, f_h, f_t, f_s = font(44, True), font(19), font(17, True), font(16), font(14)
        main_t = self.route_tiles(self.route)
        facts = [("LEVEL", self.level), ("BALLS", " > ".join(self.balls)),
                 ("EXITS", "%d%s" % (max(1, len(self.exits)),
                                     " (%d secret)" % sum(1 for e in self.exits if e[1]) if any(e[1] for e in self.exits) else "")),
                 ("ROUTE", "%.0f tiles, about %.0f s on the autopilot" % (main_t, main_t / TILES_PER_S))]
        for name, r in self.branches.items():
            facts.append((name, "%.0f tiles" % self.route_tiles(r)))
        if self.size_note:
            facts.append(("DISK", self.size_note))
        facts.append(("PROPS", ", ".join(sorted(self.uses | self._plain_props()))))
        legend_lines = []
        for n, (wx, wy, z, title, text) in enumerate(self.beats, 1):
            legend_lines.append((n, title, self._wrap(text, f_t, PANEL - 78)))
        lh = 21
        panel_h = 30 + sum(26 + lh * len(w) + 12 for _n, _t, w in legend_lines) + 40
        facts_wrapped = [(k, self._wrap(v, f_t, PANEL - 130)) for k, v in facts]
        facts_h = sum(lh * len(w) + 6 for _k, w in facts_wrapped) + 24
        HEAD = 118
        page_h = max(HEAD + PH + 24, HEAD + facts_h + panel_h + 20)
        page = Image.new("RGB", (PW + PANEL + 48, page_h), (14, 14, 24))
        dp = ImageDraw.Draw(page)
        dp.text((24, 16), self.title.upper(), font=f_title, fill=(255, 255, 255))
        tw = dp.textlength(self.title.upper(), font=f_title)
        chip = (255, 190, 60) if self.level == "MEDIUM" else (255, 90, 90)
        dp.rounded_rectangle([24 + tw + 18, 26, 24 + tw + 18 + dp.textlength(self.level, font=f_h) + 24, 58], 8, fill=chip)
        dp.text((24 + tw + 30, 31), self.level, font=f_h, fill=(0, 0, 0))
        bx = 24 + tw + 18 + dp.textlength(self.level, font=f_h) + 40
        for b in self.balls:
            dp.ellipse([bx, 28, bx + 28, 56], fill=BALLRGB[b], outline=(255, 255, 255))
            dp.text((bx + 34, 32), b, font=f_sub, fill=(220, 220, 230))
            bx += 44 + dp.textlength(b, font=f_sub)
        dp.text((26, 74), self.hook, font=f_sub, fill=(200, 205, 225))
        page.paste(big, (24, HEAD))
        dp.rectangle([23, HEAD - 1, 24 + PW, HEAD + PH], outline=(70, 70, 100))
        # the panel
        X = PW + 48
        y = HEAD
        for k, w in facts_wrapped:
            dp.text((X, y), k, font=f_s, fill=(140, 150, 185))
            for i, ln in enumerate(w):
                dp.text((X + 82, y - 2 + i * lh), ln, font=f_t, fill=(235, 235, 245))
            y += lh * len(w) + 6
        y += 10
        dp.line([X, y, X + PANEL - 30, y], fill=(70, 70, 100))
        y += 14
        for n, title, w in legend_lines:
            dp.ellipse([X, y, X + 26, y + 26], fill=(255, 255, 255))
            t = str(n)
            dp.text((X + 13 - dp.textlength(t, font=f_h) / 2, y + 3), t, font=f_h, fill=(0, 0, 0))
            dp.text((X + 38, y + 3), title, font=f_h, fill=(255, 240, 110))
            for i, ln in enumerate(w):
                dp.text((X + 38, y + 27 + i * lh), ln, font=f_t, fill=(225, 225, 235))
            y += 26 + lh * len(w) + 12
        # the key
        ky = page_h - 30
        kx = 24
        for rgb, t in [(ROUTE_RGB, "the route")] + [(BRANCH_RGBS[i % 3], "branch " + n) for i, n in enumerate(self.branches)]:
            dp.line([kx, ky + 8, kx + 34, ky + 8], fill=rgb, width=4)
            dp.text((kx + 42, ky), t, font=f_s, fill=(200, 200, 215))
            kx += 60 + dp.textlength(t, font=f_s)
        dp.text((kx + 10, ky), "dashed arc = a flight   |   R S G = a ball pad   |   prototype: the draft's own CGA picture, "
                "never played", font=f_s, fill=(150, 150, 170))
        page.save(out)
        return page

    def _plain_props(self):
        out = set()
        for kind, k in self.glyphs:
            if kind in ("pad", "cup", "lift", "hump", "pit", "chute"):
                out.add({"pad": "ball pads", "lift": "lift"}.get(kind, kind))
            if kind == "bumper":
                out.add("bumper")
        if any("surface ice" in ln for ln in self.lines):
            out.add("ice")
        if any("surface sand" in ln for ln in self.lines):
            out.add("sand")
        if any("surface bounce" in ln for ln in self.lines + self.rooms):
            out.add("bounce")
        if any(ln.startswith("teleport") for ln in self.lines):
            out.add("teleport")
        return out

    @staticmethod
    def _wrap(text, f, width):
        d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
        out, cur = [], ""
        for w in text.split():
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= width:
                cur = t
            else:
                out.append(cur)
                cur = w
        if cur:
            out.append(cur)
        return out or [""]

    @staticmethod
    def _tag(d, x, y, t, rgb, u):
        f = font(int(7 * u), True)
        w = d.textlength(t, font=f)
        d.rectangle([x - 2 * u, y - 1 * u, x + w + 2 * u, y + 9 * u], fill=(10, 10, 25, 215))
        d.text((x, y), t, font=f, fill=rgb + (255,))

    # ---- everything ---------------------------------------------------------------------------------
    def build(self, here=None):
        here = here or HERE
        tag = self.tag.lower()
        bbc = os.path.join(here, tag + ".bbc")
        self.write_bbc(bbc)
        work = os.path.join(ROOT, "build", "bzproto", tag)
        pic, meta = self.picture(bbc, work)
        sj = os.path.join(work, "size.json")
        if "--size" in sys.argv:
            self.measure(bbc, sj)
        if os.path.exists(sj):
            z = json.load(open(sj))
            self.size_note = "about %.0f KB (the play compile packs to %.1f KB; + %.1f for occluders)" % (
                (z["lzb"] + OCC_ALLOW) / 1024.0, z["lzb"] / 1024.0, OCC_ALLOW / 1024.0)
        self.sheet(pic, meta, os.path.join(here, tag + ".png"))
        self._crop.save(os.path.join(work, "crop.png"))
        t = self.route_tiles(self.route)
        lo, hi = self.extent()
        print("%s: %d x %d px picture, %d tiles across of 50; the route %.0f tiles (about %.0f s)%s; %d props lines"
              % (self.tag, meta["width"], meta["lines"], hi - lo, t, t / TILES_PER_S,
                 "".join("; %s %.0f" % (n, self.route_tiles(r)) for n, r in self.branches.items()), len(self.lines)))


def index(here=HERE):
    """index.png: every prototype's picture (build/bzproto/<tag>/crop.png) on one page, in the README's order"""
    order = [ln.split()[0] for ln in open(os.path.join(here, "ORDER")).read().splitlines() if ln.strip()]
    titles = dict(ln.split(None, 2)[::2] for ln in open(os.path.join(here, "ORDER")).read().splitlines() if ln.strip())
    levels = dict(ln.split(None, 2)[:2] for ln in open(os.path.join(here, "ORDER")).read().splitlines() if ln.strip())
    CW, CH, COLS = 620, 470, 4
    rows = (len(order) + COLS - 1) // COLS
    page = Image.new("RGB", (COLS * CW + 20, rows * CH + 70), (14, 14, 24))
    d = ImageDraw.Draw(page)
    d.text((20, 14), "BOUNCE BONANZA: fourteen course prototypes", font=font(30, True), fill=(255, 255, 255))
    for i, tag in enumerate(order):
        p = os.path.join(ROOT, "build", "bzproto", tag, "crop.png")
        x, y = 10 + (i % COLS) * CW, 60 + (i // COLS) * CH
        if os.path.exists(p):
            im = Image.open(p).convert("RGB")
            s = min((CW - 20) / im.width, (CH - 60) / im.height)
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS if s < 1 else Image.NEAREST)
            page.paste(im, (x + (CW - im.width) // 2, y + 44 + (CH - 60 - im.height) // 2))
        chip = (255, 190, 60) if levels[tag] == "MEDIUM" else (255, 90, 90)
        d.text((x + 10, y + 8), "%d  %s" % (i + 1, titles[tag]), font=font(22, True), fill=(255, 255, 255))
        d.text((x + 10 + d.textlength("%d  %s" % (i + 1, titles[tag]), font=font(22, True)) + 12, y + 13), levels[tag],
               font=font(15, True), fill=chip)
    page.quantize(96, dither=Image.Dither.NONE).save(os.path.join(here, "index.png"), optimize=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["index"]:
        index()
