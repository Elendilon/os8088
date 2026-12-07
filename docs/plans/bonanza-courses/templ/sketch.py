#!/usr/bin/env python3
"""THE SUNKEN TEMPLE (TEMPL): the sketch (../TEMPL.md is the design sheet).  Host-only; nothing in `make` runs it and
it ships nothing.  ../penkit.py is the pen, ../protos/protokit.py's Proto the props the pen lacks.

    python3 sketch.py [outdir]                  plan.png and iso.png
    python3 sketch.py --bbc [OUT] [--force]     the engine course (apps/bonanza/courses/templ.bbc)

ONE POOL, crossed OVER as rubber and UNDER as steel.  The altar is a drawbridge away from the start, and the bridge
is up: its plate is in the drained undercroft that only the pool's bed leads to, and the steel that sinks to the
bed is the island shrine's relic, which only the water reaches.  REFINED from the prototype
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
sys.path.insert(0, HERE)
try:                                        # the art step's file (templ/art.py): its decals, when there
    import art as ART                       # noqa: E402
except ImportError:
    ART = None

ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
MARGIN, ORIGIN, WIDTH = 7, None, None
HEAD = """
# THE SUNKEN TEMPLE (TEMPL; docs/plans/bonanza-courses/TEMPL.md): one pool, crossed twice.  The altar is a
# drawbridge away from the start and the bridge is up.  Rubber goes down the temple's flights and OVER the pool -
# down the weir's lip in the spout's current, or a swim - to the island shrine, whose relic is a STEEL pad; steel
# goes back UNDER the same water, out of the arches at its bed, along the lodestone causeway to the PLATE that
# lowers the drawbridge, over the spikes and up the lift, rubber again; up the flights, over the bridge it lowered,
# the timed bridge, the sun disc, and a Hop up to the altar's bowl.  REFINED to the course guide.  Written by
# docs/plans/bonanza-courses/templ/sketch.py --bbc --force; in no build (no BZ_COURSES entry, no pathway pad).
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

ZB, ZW, ZT, ZM, ZH = 2, 5, 7, 9, 11      # the bed and the undercroft (3 under the water: a deeper front hides a
#                                          sinking ball for over 0.5 s, TEMPL.md 11); the water; the terrace; the temple's tiers
PX0, PY0, PX1, PY1 = 22, 24, 28, 31      # THE POOL: 6 x 7

# 1. THE TEMPLE: two flights down to the terrace, a colonnade behind ----------------------------------------
p.floor("T", 23, 12, 28, 15, ZH, "the temple's top tier: the start, the altar in sight across the drawbridge")
p.start = (25, 12)
for x, h in ((23, 5), (25, 7), (27, 5)):
    p.wall(x, 11, x + 1, 12, ZH + h, col=STONE, note="the colonnade")
p.floor("T", 23, 15, 24, 16, ZH - 1)
p.floor("T", 27, 15, 28, 16, ZH - 1)
p.ramp("S", "y", 24, 15, 27, 17, ZH, ZM, "the upper flight, 3 wide")
p.floor("T", 22, 16, 24, 18, ZM, "the middle tier: a landing one row deep between the flights")
p.floor("T", 27, 16, 29, 18, ZM)
p.floor("T", 24, 17, 27, 18, ZM)
p.floor("T", 22, 18, 24, 19, ZM - 1)
p.floor("T", 27, 18, 29, 19, ZM - 1)
p.ramp("S", "y", 24, 18, 27, 20, ZM, ZT, "the lower flight")
p.floor("G", 22, 19, 24, 22, ZT, "the TERRACE: the hub")
p.floor("G", 27, 19, 30, 24, ZT)
p.floor("G", 24, 20, 27, 24, ZT)
p.guard(28, 23, 30, 24, sides=["+y"])
p.guard(29, 19, 30, 23, sides=["+x"])
# the GHAT: steps down into the water
p.ramp("S", "y", 21, 22, 24, 24, ZT, ZW, "the ghat: down into the pool, and down onto the weir")
p.guard(21, 22, 22, 24, sides=["-x"])
p.guard(21, 22, 22, 23, sides=["-y"])

# 2. THE POOL -------------------------------------------------------------------------------------------------
URNS = [(24, 25), (25, 28)]                              # the lily urns' piers
SPOUT = (27, 26)                                         # the spout's pier, in the glass wall
RIPPLE = {(23, 25), (24, 29)}
SY = PY1 - 3                                             # the shrine's back row (it is 3 rows, to the pool's front)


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
p.blower(SPOUT[0], SPOUT[1], "-x", (21, SY - 3, 26, SY - 1), 3, flag=True)   # MEASURED: TEMPL.md 3
p.floor("M", 21, PY0, 22, SY, ZW, "the WEIR: the pool's open lip, from the ghat's foot to the shrine")
# the SHRINE: an island the pool alone reaches
p.floor("K", 20, SY, 22, PY1, ZW, "the island SHRINE: its landing")
p.floor("K", 17, SY, 20, PY1, ZW + 0.5, "...and its dais: a half step up (rolled)")
p.guard(17, PY1 - 1, 22, PY1, sides=["+y"])
p.wall(16, SY, 17, SY + 1, ZW + 6, col=GOLD, note="the shrine's obelisks")
p.wall(16, SY + 2, 17, SY + 3, ZW + 6, col=GOLD)
p.wall(16, SY + 1, 17, SY + 2, ZW + 2, col=STONE, note="the shrine's altar stone, between them: its back is shut")
p.pad("steel", 19, SY + 1)         # the shrine's relic: a steel ball at the head of its dais
# the pool's glass front on its kerb; the ARCH
ARCH = (22, PY1 - 1)                # two arches side by side: the way out is 2 wide (BAY's lesson: a steel ball
for x in range(PX0, PX1 + 1):       # under water holding a diagonal jams in a 1-wide arch)
    if x not in (ARCH[0], ARCH[0] + 1):
        p.wall(x, PY1, x + 1, PY1 + 1, ZB + 0.5, col=STONE)
p.wall(PX1, PY0, PX1 + 1, PY1, ZB + 0.5, col=STONE, note="the kerb under the glass")
for x in (ARCH[0], ARCH[0] + 1):     # rails 1.5 high, the least (SPEC.md 142.35.2): the 2-unit rail over the
    p.raw("arch %d %d +y guard height 1.5" % (x, ARCH[1]))   # arch's wall hid the sinking steel for over 0.5 s
p.guard(PX1 - 1, PY0, PX1, PY1, sides=["+x"])
p.guard(ARCH[0] + 2, PY1 - 1, PX1, PY1, sides=["+y"])   # (not over the arches: a rail there shuts them)

# 3. THE UNDERCROFT: the drained court under the glass, all of it in view ---------------------------------------
UY = PY1 + 1                        # the court's back row; the causeway is its middle row
p.floor("U", ARCH[0], PY1, ARCH[0] + 2, PY1 + 1, ZB, "out of the arches")
p.floor("U", 21, UY, 24, UY + 3, ZB, "the UNDERCROFT: the arch's court")
p.flag(22, UY + 1, ball="steel", name="flag 2 (steel): the undercroft")
p.floor("U", 24, UY + 1, 29, UY + 2, ZB, "the LODESTONE CAUSEWAY, 1 wide, 5 long")
p.floor("U", 26, UY + 2, 27, UY + 3, ZB, "the spur: the hourglass, under the lodestones")
p.floor("U", 25, UY + 4, 28, UY + 5, ZB, "the lodestones' pier")
for x in (25, 26, 27):
    p.magnet(x, UY + 4, "-y", rng=3, strength=8)    # MEASURED: TEMPL.md 3
p.plate(28, UY + 1, "plus")
p._use("pickups")
p.raw("prop hourglass 26 %d" % (UY + 2))   # (the kit's pickup() trips on its own glyph: laid raw)
p.floor("U", 29, UY, 32, UY + 3, ZB, "the corner court")
p.cut(31, UY + 2, "down")
p.cut(21, UY + 2, "left")
p.floor("U", 29, 24, 32, UY, ZB, "the east arm, up to the lift")
p.spikes(29, 25, 32, 30)
p.raw("prop platform 30 23 %d period 256 dwell 16 seed 16" % (ZT - ZB))    # MEASURED: seed 16 meets the route
#                     demo at the foot with the slab coming down (38.5 s); 24 - 48 make the autopilot wait out a whole
#                     period and give up, 0 - 8 and 208 - 240 cost 2 s (TEMPL.md 3)
p.g("lift", at=(30, 23), rise=ZT - ZB, z=ZB)
p.pad("rubber", 28, 22)          # (back from the terrace's rail, which hid a quarter of it at (29, 23))
p.wall(30, 22, 31, 23, ZT + 3, col=STONE, note="the lift's tower: a ball that rolls on across the slab stops on it")

# 4. THE BRIDGES and the SANCTUM: afloat at the terrace's level, off its west end ----------------------------------
ZA = ZT + 1
p.floor("B", 19, 19, 22, 21, ZT)
p.bridge(19, 19, 22, 21, ch="plus")
p.floor("G", 17, 19, 19, 21, ZT, "the pier")
p.float(17, 19, 19, 21, thick=2)
p.wall(18, 19, 19, 20, ZT + 3, col=GOLD, note="the pier's lantern", thick=5)
p.flag(18, 20, name="flag 3: the pier")
p.floor("B", 14, 19, 17, 21, ZT)
p.bridge(14, 19, 17, 21, period=256, on=160)   # MEASURED: TEMPL.md 3
p.floor("A", 12, 19, 14, 22, ZT, "the sanctum's apron")
p.guard(12, 19, 14, 20, sides=["-y"])
p.floor("A", 9, 19, 12, 22, ZT, "the SUN DISC")
p.turntable(9, 19, 3, "oo./.o./.oo", seed=64)   # MEASURED: 64 and 192 give a demo no flight of which pans
#                                                     (G3); 96 and 224 panned the Hercules 2 columns, 32 and 160 the CGA 1 (TEMPL.md 3)
p.floor("A", 10, 17, 11, 19, ZT, "the ray: level with the disc")
p.guard(10, 17, 11, 19, sides=["-x", "+x"])
p.floor("A", 8, 12, 13, 17, ZA, "the ALTAR: a 1-unit Hop up off the ray")
p.octa(8, 12, 13, 17)
p.cup(10, 14)
p.exit("EXIT: the altar's bowl")
p.float(8, 12, 13, 17, thick=2)
p.float(10, 17, 11, 19, thick=1)
p.float(9, 19, 14, 22, thick=2)
p.wall(9, 11, 10, 12, ZA + 4, col=GOLD, note="the altar's obelisks", thick=6)
p.wall(11, 11, 12, 12, ZA + 4, col=GOLD, thick=6)

# the clocks: the PICK is a STELE IN RISING WATER - the temple sinking as the time goes (templ/CLOCKS.md; its
# frames are drawn, priced and checked in templ/clocks/frames.py).  A clock frame is code in tools/bbcourse.py, which
# an art step may not change, so the frames are named here THE MOMENT the tool knows them (CLOCKS.md, "Tool
# support"); until then the course ships the tool's crystal.  `--flood` forces the names (a file that compiles only
# once they are in).  The file's order is the route's: the water at the stele's foot at the temple, half way up it
# in the undercroft, at the digits' sill at the altar.  No clock moved for the art.
CLOCK_FRAMES = ("flood0", "flood1", "flood2")


def _frames():
    if "--flood" in sys.argv:
        return CLOCK_FRAMES
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 3
    except Exception:
        return (None,) * 3


_FR = _frames()
p.clock(28, 12, ZH, "temple", own_tile=True, frame=_FR[0])
p.clock(28, UY, ZB, "undercroft", own_tile=True, frame=_FR[1])  # between the glass's kerb and the plate: in view from the ghat,
#                                                  the shrine, the undercroft, the spikes and the lift's head (G12), and
#                                                  in front of no lane a ball rolls along (a clock on the east arm's
#                                                  side hid the steel ball on the spikes, TEMPL.md 11)
p.clock(8, 13, ZA, "altar", frame=_FR[2])
if ART:
    p.comment("ART (docs/plans/bonanza-courses/templ/art.py draws the files and places them: templ/ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)

p.route = [(25.5, 12.5), (25.5, 15), (25.5, 17.5), (25.5, 20), (23, 21.5), (21.5, 22.5), (21.5, 23.5),
           (21.5, 25.5), (21.5, SY - 0.5), (20.5, SY + 1.5), (18.5, SY + 1.5),        # the weir's lip, the shrine
           (20.5, SY + 1.5),         # the dive: no way in the water (a way is a PICTURE point on the water's top,
           #                           which a steel ball on the bed never is: the search finds the sink and the arch)
           (22.5, PY1 + 0.5), (22.5, UY + 1.5), (23.5, UY + 1.5), (28.5, UY + 1.5), (30.2, UY + 1.2),
           (30.5, 29.5), (30.5, 25), (30.5, 24.5),
           (30.5, 23.5), (28.5, 22.5), (28, 21.5), (25, 20.5), (22.5, 20), (20, 20), (18, 20.5), (15, 20),
           (13, 20.5), (10.5, 20.5), (10.5, 19), (10.5, 17), (10.5, 14.5)]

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
