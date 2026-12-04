#!/usr/bin/env python3
"""THE SUNKEN TEMPLE (TEMPL): the sketch (../TEMPL.md is the design sheet).  Host-only; nothing in `make` runs it and
it ships nothing.  ../penkit.py is the pen, ../protos/protokit.py's Proto the props the pen lacks.

    python3 sketch.py [outdir]                  plan.png and iso.png
    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/templ.bbc)

ONE POOL, crossed OVER as rubber and UNDER as steel.  The altar is a drawbridge away from the start, and the bridge
is up: its plate is in the drained undercroft that only the pool's bed leads to.  REFINED from the prototype
(protos/templ.png, the script that drew it is this one's history): every number here is the course as it passes
the course guide (TEMPL.md 10 - 13).
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
from penkit import DIRV                    # noqa: E402,F401
from protokit import Proto                 # noqa: E402

ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
MARGIN, ORIGIN, WIDTH = 7, None, None
HEAD = """
# THE SUNKEN TEMPLE (TEMPL; docs/plans/bonanza-courses/TEMPL.md): one pool, crossed twice.  Rubber SWIMS it for the
# ring key on the island shrine; steel SINKS through it, rolls its bed out of the arch to the undercroft and presses
# the plate that lowers the drawbridge; rubber again, up the lift and the temple's flights, over the bridge to the
# altar.  REFINED to the course guide.  Written by docs/plans/bonanza-courses/templ/sketch.py --bbc --force; in no
# build (no BZ_COURSES entry, no pathway pad).
course TEMPL "The Sunken Temple"
guide                     # a REAL course: held to the course guide's checkable rules
width %d
origin %d
ball rubber
uses %s
palette 2 ground 1
music sunkentemple        # its own song (TEMPL.md section 16)
medals %d %d
limit 99
target 90
"""
PALETTE = "2 ground 1"
MEDALS = (60, 78)


class Temple(Proto):
    def make_head(self):
        lo, hi = self.extent()
        width = WIDTH or max(64, (((hi - lo + 2 * MARGIN) * 16 + 7) // 8 + 7) // 8 * 8)
        origin = ORIGIN if ORIGIN is not None else (MARGIN - lo) * 16
        return HEAD % ((width, origin, " ".join(sorted(self.uses))) + MEDALS)

    """the kit's sheet, and over it the props the course's picture cannot show (a key and a shut gate are
    lanes, drawn in play; a lift's slab is a sprite): small tags, placed as the kit places its own"""
    labels = []                           # (wx, wy, z, text, rgb)

    def label(self, wx, wy, z, text, rgb=(255, 240, 110)):
        self.labels.append((wx, wy, z, text, rgb))

    def sheet(self, pic, meta, out, K=2, SS=2):
        page = Proto.sheet(self, pic, meta, out, K, SS)
        bg, px = pic.getpixel((0, 0)), pic.load()
        W, H = pic.size
        xs = [x for y in range(0, H, 2) for x in range(0, W, 2) if px[x, y] != bg]
        ys = [y for y in range(0, H, 2) for x in range(0, W, 2) if px[x, y] != bg]
        cx0, cy0 = max(0, min(xs) - 28), max(0, min(ys) - 40)      # (the kit's own crop)
        d = ImageDraw.Draw(page, "RGBA")
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
        for wx, wy, z, text, rgb in self.labels:
            x = 24 + (meta["x0"] + 16 * (wx - wy) - cx0) * K
            y = 118 + (8 * (wx + wy) - 8 * z + meta["y0"] - cy0) * K
            w = d.textlength(text, font=f)
            d.rectangle([x - w / 2 - 4, y - 9, x + w / 2 + 4, y + 8], fill=(10, 10, 25, 215), outline=rgb + (255,))
            d.text((x - w / 2, y - 8), text, font=f, fill=rgb + (255,))
        page.save(out)
        return page


p = Temple("TEMPL", "The Sunken Temple", "HARD",
           "One pool, crossed twice: swim it as rubber for the key, then sink through it as steel to lower your own bridge.",
           ["rubber", "steel"], palette=PALETTE, medals=(60, 78))
STONE, DEEP, GOLD, MOSS = (200, 190, 160), (110, 120, 150), (240, 210, 90), (120, 190, 130)
for s, c in (("T", STONE), ("S", (225, 215, 185)), ("G", (215, 205, 175)), ("K", GOLD), ("D", STONE), ("U", DEEP),
             ("B", (200, 150, 90)), ("A", GOLD), ("M", MOSS)):
    p.col(s, c)

ZB, ZW, ZT, ZM, ZH = 0, 5, 7, 9, 11      # the bed and the undercroft; the water; the terrace; the temple's tiers
PX0, PY0, PX1, PY1 = 22, 24, 28, 33      # THE POOL: 6 x 9

# 1. THE TEMPLE: two flights down to the terrace, a colonnade behind ----------------------------------------
p.floor("T", 23, 10, 28, 13, ZH, "the temple's top tier: the start, and the drawbridge's head")
p.start = (25, 10)
for x, h in ((23, 5), (25, 7), (27, 5)):
    p.wall(x, 9, x + 1, 10, ZH + h, col=STONE, note="the colonnade")
p.floor("T", 23, 13, 24, 14, ZH - 1)
p.floor("T", 27, 13, 28, 14, ZH - 1)
p.ramp("S", "y", 24, 13, 27, 15, ZH, ZM, "the upper flight, 3 wide")
p.floor("T", 22, 14, 24, 18, ZM, "the middle tier")
p.floor("T", 27, 14, 29, 18, ZM)
p.floor("T", 24, 15, 27, 18, ZM)
p.floor("T", 22, 18, 24, 19, ZM - 1)
p.floor("T", 27, 18, 29, 19, ZM - 1)
p.ramp("S", "y", 24, 18, 27, 20, ZM, ZT, "the lower flight")
p.floor("G", 22, 19, 24, 22, ZT, "the TERRACE: the hub")
p.floor("G", 27, 19, 30, 24, ZT)
p.floor("G", 24, 20, 27, 24, ZT)
p.guard(28, 23, 30, 24, sides=["+y"])
p.guard(29, 19, 30, 23, sides=["+x"])
# the GHAT: steps down into the water
p.ramp("S", "y", 22, 22, 24, 24, ZT, ZW, "the ghat: down into the pool")

# 2. THE POOL -------------------------------------------------------------------------------------------------
URNS = [(23, 26), (25, 29), (23, 30)]                    # the lily urns' piers
SPOUT = (27, 28)                                         # the spout's pier, in the glass wall
RIPPLE = {(23, 25), (24, 31)}


def pool(dry):
    """the water, laid a row's run at a time round the cells that are stone (a `water` overlays a floor)"""
    for y in range(PY0, PY1):
        x = PX0
        while x < PX1:
            if (x, y) in dry:
                x += 1
                continue
            x1 = x
            while x1 < PX1 and (x1, y) not in dry:
                x1 += 1
            rip = sorted(c for c in RIPPLE if c[1] == y and x <= c[0] < x1)
            p.water(x, y, x1, y + 1, ZW, ZB, extra=("ripple " + " ".join("%d %d" % c for c in rip)) if rip else "")
            x = x1


pool(set(URNS) | {SPOUT})
# (the prototype's DIVING STONE off the terrace, its ring gate and the shrine's key are gone: the steel pad is the
# shrine's own relic, and the dive is off the shrine's landing beside the arches - TEMPL.md 11)
p.flag(24, 21, name="flag 1: the terrace, before the swim")
# the lily urns: bumpers on their own piers (pillars on the bed)
for ux, uy in URNS:
    p.floor("K", ux, uy, ux + 1, uy + 1, ZW)
    p.bumper(ux, uy)
# the SPOUT: a blower on a pier in the glass wall, and the weir it blows toward
p.floor("K", SPOUT[0], SPOUT[1], SPOUT[0] + 1, SPOUT[1] + 1, ZW)
p.blower(SPOUT[0], SPOUT[1], "-x", (21, 27, 26, 29), 3, flag=True)   # MEASURED: TEMPL.md 3
p.floor("M", 21, 24, 22, 30, ZW, "the WEIR: the pool's open lip")
# the SHRINE: an island the pool alone reaches
p.floor("K", 20, 30, 22, 33, ZW, "the island SHRINE: its landing")
p.floor("K", 17, 30, 20, 33, ZW + 0.5, "...and its dais: a half step up (rolled)")
p.guard(17, 32, 22, 33, sides=["+y"])
p.wall(16, 30, 17, 31, ZW + 6, col=GOLD, note="the shrine's obelisks")
p.wall(16, 32, 17, 33, ZW + 6, col=GOLD)
p.pad("steel", 18, 31)             # the shrine's relic: a steel ball on its dais
# the pool's glass front on its kerb; the ARCH
ARCH = (22, 32)                     # two arches side by side: the way out is 2 wide (BAY's lesson: a steel ball
for x in range(PX0, PX1 + 1):       # under water holding a diagonal jams in a 1-wide arch)
    if x not in (ARCH[0], ARCH[0] + 1):
        p.wall(x, PY1, x + 1, PY1 + 1, ZB + 0.5, col=STONE)
p.wall(PX1, PY0, PX1 + 1, PY1, ZB + 0.5, col=STONE, note="the kerb under the glass")
p.arch(ARCH[0], ARCH[1], "+y", guard=True)
p.arch(ARCH[0] + 1, ARCH[1], "+y", guard=True)
p.guard(PX1 - 1, PY0, PX1, PY1, sides=["+x"])
p.guard(ARCH[0] + 2, PY1 - 1, PX1, PY1, sides=["+y"])   # (not over the arches: a rail there shuts them)

# 3. THE UNDERCROFT: the drained court under the glass, all of it in view ---------------------------------------
p.floor("U", ARCH[0], PY1, ARCH[0] + 2, PY1 + 1, ZB, "out of the arches")
p.floor("U", 21, 34, 24, 37, ZB, "the UNDERCROFT: the arch's court")
p.flag(22, 35, ball="steel", name="flag 2 (steel): the undercroft")
p.floor("U", 24, 35, 29, 36, ZB, "the LODESTONE CAUSEWAY, 1 wide, 5 long")
p.floor("U", 26, 36, 27, 37, ZB, "the spur: the hourglass, under the lodestones")
p.floor("U", 25, 38, 28, 39, ZB, "the lodestones' pier")
for x in (25, 26, 27):
    p.magnet(x, 38, "-y", rng=3, strength=8)    # MEASURED: TEMPL.md 3
p.plate(28, 35, "plus")
p._use("pickups")
p.raw("prop hourglass 26 36")       # (the kit's pickup() trips on its own glyph: laid raw)
p.floor("U", 29, 34, 32, 37, ZB, "the corner court")
p.cut(31, 36, "down")
p.cut(21, 36, "left")
p.floor("U", 29, 24, 32, 34, ZB, "the east arm, up to the lift")
p.spikes(29, 26, 32, 31)
p.raw("prop platform 30 23 %d period 256 dwell 16" % (ZT - ZB))
p.g("lift", at=(30, 23), rise=ZT - ZB, z=ZB)
p.pad("rubber", 29, 23)
p.wall(30, 22, 31, 23, ZT + 3, col=STONE, note="the lift's tower: a ball that rolls on across the slab stops on it")

# 4. THE BRIDGES and the SANCTUM: afloat, off the top tier's west end ------------------------------------------
ZA = ZH + 1
p.floor("B", 19, 11, 23, 13, ZH)
p.bridge(19, 11, 23, 13, ch="plus")
p.floor("G", 17, 11, 19, 13, ZH, "the pier")
p.float(17, 11, 19, 13, thick=2)
p.wall(18, 11, 19, 12, ZH + 3, col=GOLD, note="the pier's lantern", thick=5)
p.flag(18, 12, name="flag 3: the pier")
p.floor("B", 13, 11, 17, 13, ZH)
p.bridge(13, 11, 17, 13, period=256, on=160)   # MEASURED: TEMPL.md 3
p.floor("A", 11, 11, 13, 14, ZH, "the sanctum's apron")
p.guard(11, 11, 13, 12, sides=["-y"])
p.floor("A", 8, 11, 11, 14, ZH, "the SUN DISC")
p.turntable(8, 11, 3, "oo./.o./.oo")
p.floor("A", 9, 9, 10, 11, ZH, "the ray: level with the disc")
p.guard(9, 9, 10, 11, sides=["-x", "+x"])
p.floor("A", 7, 4, 12, 9, ZA, "the ALTAR: a 1-unit Hop up off the ray")
p.octa(7, 4, 12, 9)
p.cup(9, 6)
p.exit("EXIT: the altar's bowl")
p.float(7, 4, 12, 9, thick=2)
p.float(9, 9, 10, 11, thick=1)
p.float(8, 11, 13, 14, thick=2)
p.wall(8, 3, 9, 4, ZA + 4, col=GOLD, note="the altar's obelisks", thick=6)
p.wall(10, 3, 11, 4, ZA + 4, col=GOLD, thick=6)

p.clock(28, 10, ZH, "temple", own_tile=True)
p.clock(20, 34, ZB, "pool", own_tile=True)
p.clock(7, 5, ZA, "altar")

p.route = [(25.5, 10.5), (25.5, 13), (25.5, 15), (25.5, 18), (25.5, 20), (23, 21.5), (22.5, 23.2), (22.5, 24.5),
           (21.5, 24.5), (21.5, 27), (21.5, 29.5), (20.5, 31.5), (18.5, 31.5),               # the weir's lip, the shrine
           (20.5, 31.5), (21.5, 31.5), (22.5, 31.5), (22.5, 32.5),                          # the dive
           (22.5, 33.5), (22.8, 35.5), (28.5, 35.5), (30.2, 35.2), (30.5, 31.5), (30.5, 26), (30.5, 24.5),
           (30.5, 23.5), (29.5, 23.5), (28, 21.5), (25.5, 20), (25.5, 18), (25.5, 15),
           (25.5, 13), (23, 12), (19, 12), (18.5, 12.5), (17, 12), (13, 12), (11.5, 12.5), (9.5, 12.5), (9.5, 11),
           (9.5, 9), (9.5, 6.5)]

p.label(30.5, 23.5, ZB + 3, "LIFT", (255, 120, 255))
p.label(28.3, 37.6, ZB, "PLATE +", (255, 255, 255))
p.label(18.5, 12.9, ZH - 1.2, "FLAG", (255, 140, 220))
p.label(21, 12, ZH + 1.6, "DRAWBRIDGE +", (255, 255, 255))
p.label(15, 12, ZH + 1.6, "TIMED", (255, 255, 255))

p.beat(21.5, 12.5, "The altar, a bridge away", "The altar is in sight of the start, across a drawbridge that is UP. "
       "Its plate is under the pool. Down the temple's two flights to the terrace.", z=ZH - 0.6)
p.beat(23.2, 27.4, "The swim", "Down the ghat into the pool: rubber FLOATS, slowly. The spout's current pushes west "
       "over the weir's open lip (a kill) and the lily urns are bumpers that kick you toward it. Swim wide and slow, "
       "or run the lip itself in the wind.")
p.beat(19.5, 31.5, "The island shrine", "Only the water reaches it. A Hop up its dais for the ring key, then the swim "
       "again, back to the ghat (a key is kept through a respawn: drown now and you need not swim twice).")
p.beat(26.5, 25, "The diving stone", "The key opens the gate: a flag, a steel pad, and past the stone's tip "
       "nothing but water, two units down.", z=ZT + 0.8)
p.beat(26.2, 30, "The dive", "Steel SINKS through the water rubber floated on. Seen through the glass front, it rolls "
       "the bed round the piers the urns stand on, to the arch.", z=ZB + 1)
p.beat(25.4, 34.1, "The lodestone causeway", "The drained undercroft. One tile wide, and three lodestones drag steel "
       "at the open front edge: lean back. The plate at its end lowers the drawbridge. The hourglass is on the spur, "
       "under the magnets.", z=ZB)
p.beat(30.5, 28.5, "The spikes and the lift", "A carpet only steel rides: it is also why a rubber ball that takes "
       "the lift down cannot press the plate. The lift climbs 7 to the terrace; its head is a rubber pad.")
p.beat(25.5, 16.5, "Back where you began", "Up both flights to the start: your bridge is down. A flag on the pier, "
       "then a second bridge on a timer, down half the time: wait for it.")
p.beat(9.5, 12.5, "The sun disc", "A quarter-turn table. Its spokes line up with the bridge, then with the altar's "
       "ray: roll to the hub, wait out a turn, leave by the side, along the ray, and Hop up onto the altar: the bowl.", z=ZH + 0.6)

def main():
    if sys.argv[1:2] == ["--bbc"]:
        out = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else \
            os.path.join(ROOT, "apps", "bonanza", "courses", "templ.bbc")
        if os.path.exists(out) and "--force" not in sys.argv:
            sys.exit("sketch.py: %s exists; --force to re-emit it" % out)
        p.write_bbc(out)
        lo, hi = p.extent()
        print("%s: wx - wy %d .. %d (%d tiles across)" % (out, lo, hi, hi - lo))
        return
    o = sys.argv[1] if len(sys.argv) > 1 else HERE
    p.head = p.make_head()
    p.route = [(q[0], q[1]) for q in p.route]
    p.branches = {n: [(q[0], q[1]) for q in r] for n, r in p.branches.items()}
    p.iso(os.path.join(o, "iso.png"))
    p.plan(os.path.join(o, "plan.png"))


if __name__ == "__main__":
    main()
