#!/usr/bin/env python3
"""PROTOTYPE 11, DRAGON'S SPINE (SPINE): a sleeping dragon, run from the tip of its tail to its head.  HARD,
rubber and steel, one exit.

The idea: the route is the dragon's BACK, and its SPINES are a row of pop-up spikes whose timers are stepped
from cell to cell, so they rise and fall as a WAVE that travels from tail to head.  Surf just behind the wave,
or let it pass.  At the hip the road forks: the HIGH ROAD stays on the spine as rubber (quick, and all timing),
the LOW ROAD turns the ball to steel and walks the SCALES of the flank (fixed spikes only steel rides).

    python3 spine.py [--size]        # spine.bbc, spine.png

Three things this file does that the kit does not (nothing outside this file is touched):
  - a course title takes no apostrophe and a branch name 1 - 5 characters, so the DRAFT says "Dragons Spine" and
    `branch SCALE`; the sheet says what is meant;
  - the picture job draws every lane at pose 0, where a pop-up spike is four slits in the floor.  The spines are
    the course, so `picture` below paints the ones that are UP on step SNAP with the compiler's own blades
    (bbcourse.spike_pix, SPIKE_POPFEET): one frozen frame of the wave, in the game's art;
  - a see-saw's plate slopes half a unit a tile whatever its length (SPEC.md 142.42.2), so `plate` lays the
    overlay's heights by that rule (the kit's own draws every plate a unit either way).
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
import protokit
from protokit import Proto
from penkit import DIRV                       # noqa: E402

ORIGIN = 272                         # REFINED: the one lattice of five (272 - 336) on which no Hop pans (GUIDE G3, SPINE.md section 11)
WIDTH = None
HEAD = """
# SPINE (docs/plans/bonanza-courses/SPINE.md): DRAGON'S SPINE, a sleeping dragon run from the tip of its tail to
# its head while its spines - pop-up spikes on stepped timers - ripple from tail to head in a WAVE.  At the hip
# the road forks by BALL: rubber hops the gaps between the vertebrae behind the wave (the route demo); steel
# cannot hop a gap but rides any spike, so it walks the scales of the flank (the SCALE branch).  HARD, rubber
# and steel, one exit.  REFINED to the course guide (SPINE.md sections 10 - 13).  Written by
# docs/plans/bonanza-courses/spine/sketch.py --bbc --force; NOT in the build (no BZ_COURSES entry, no pad).
course SPINE "Dragons Spine"
guide                     # a REAL course: held to the course guide's checkable rules
"""
TAIL = """music dragonspine       # its own song (SPINE.md section 16)
limit 99
target 90
"""


class Dragon(Proto):
    def make_head(self):
        """the kit's head (width and origin from the course's extent) as a REAL course's"""
        h = Proto.make_head(self).split("\n")
        keep = [ln for ln in h if ln.split()[:1] and ln.split()[0] in ("width", "origin", "ball", "uses", "palette", "medals")]
        if ORIGIN is not None:
            keep = [("origin %d" % ORIGIN) if ln.startswith("origin") else ln for ln in keep]
        if WIDTH is not None:
            keep = [("width %d" % WIDTH) if ln.startswith("width") else ln for ln in keep]
        return HEAD.lstrip("\n") + "\n".join(keep) + "\n" + TAIL


PAL = "0 dim"                        # green and brown scales over a dark red belly (tried: "0", "2", ground 1)
for a in sys.argv:                   # (experiments: --pal="0", --pal="0 dim ground 1", --ground)
    if a.startswith("--pal="):
        PAL = a[6:]
FLOAT = "--ground" not in sys.argv   # the dragon floats (a slab's short faces); --ground: faces to the ground
SNAP = 40                            # the step the sheet's frame of the wave is taken on
p = Dragon("SPINE", "Dragon's Spine", "HARD",
          "Run the sleeping dragon's back from tail to head while its spines ripple past in a wave.",
          ["rubber", "steel"], palette=PAL, medals=(60, 78))
GREEN, BELLY, BONE, WING, HORN = (110, 200, 110), (230, 120, 110), (240, 240, 220), (250, 220, 90), (250, 240, 200)
for s, c in (("T", GREEN), ("B", GREEN), ("F", BELLY), ("N", GREEN), ("H", GREEN), ("W", WING), ("K", BONE)):
    p.col(s, c)

POPS = []                            # (x, y, period, on, seed): every pop-up spike, for the frozen frame


def pop(x, y, period, on, seed):
    seed = int(round(seed)) % period
    p.popspikes([(x, y)], period, on, seed=seed)
    POPS.append((x, y, period, on, seed))


def wave(cells, period, on, step, seed=0):
    """spines whose timers are stepped by their DISTANCE along the body: the wave runs tail to head, a tile
    every `step` steps"""
    for x, y, d in cells:
        pop(x, y, period, on, seed - d * step)


def plate(x0, y0, x1, y1, pivot, rest, period=None, flat=None):
    """a see-saw along x, and its overlay heights at rest: half a unit a tile from the pivot"""
    p.seesaw(x0, y0, x1, y1, "x", pivot, rest=rest, period=period, flat=flat, sec="W")
    n, s = x1 - x0, (-1 if rest == "+" else 1)
    for x in range(x0, x1):
        for y in range(y0, y1):
            a, b = pivot + s * 0.5 * (x - x0 - n / 2), pivot + s * 0.5 * (x + 1 - x0 - n / 2)
            p.cells[(x, y)] = (a, b, b, a)


# 1. THE TAIL: its last leg, the lesson -------------------------------------------------------------------------
# REFINED: the prototype's tail (the spade, the curl, legs G - A: 135 tiles) is down to its last leg, 3 x 5 - the one-
# part limit and the run's length (SPINE.md section 9).  The run starts at its tip: the lesson (the wave passing
# up the spine column at a quarter of the back's pace) and one tail plate that shuts the right lane, so the
# column has to be crossed once behind the wave before the hip
ZT = 3
ZB = ZT + 2                          # the hip, the tail, the back's first vertebra
p.floor("T", 39, 43, 44, 46, ZB, "the tail's last leg, 5 x 3: the lesson")
p.start = (43, 45)
p.cut(43, 43, "right")
p.floor("T", 38, 43, 39, 46, ZB, "the waist, the flag (REFINED: three wide - a ball the flag respawned rolled off a one-tile waist)")
p.flag(38, 44, name="flag 0: before the back")
# the tail's spines: the middle row, a slow wave (a tile every 32 steps: 1.7 tiles a second)
wave([(x, 44, 43 - x) for x in range(43, 39, -1)], 256, 96, 32)
p.wall(41, 45, 42, 46, ZB + 1.5, col=BONE, note="a tail plate: the near lane is shut")

# 2. THE HIP and THE BACK: three vertebrae up the screen, a gap between each, a faster wave ------------------
# REFINED: the back runs on the DIAGONAL (-x and -y at once), straight up the screen.  Laid along x, as the
# prototype had it, every Hop over a gap flew sideways across the screen and the camera panned under it (GUIDE G3,
# refused on all four of the camera's framings: SPINE.md section 11); a flight up the screen pans no column
p.floor("B", 34, 40, 38, 46, ZB, "the HIP, 4 x 6")
p.cut(34, 45, "left")
VZ = [ZB, ZB + 0.5, ZB + 1]
# every gap steps UP, head-ward, half a unit (the withers level with the last): steel never crosses an upward gap,
# and rubber crosses them only off the hip's run-up (SPINE.md section 3)
VC = [(33 - 4 * i, 39 - 4 * i) for i in range(3)]   # each vertebra's centre: a 3 x 3 square on the diagonal x - y = -6
BACK_D0 = 74                         # x + y of the hip's corner (34, 40): a cell's distance along the back is (74 - x - y) / 2
back = []
for i, ((cx, cy), vz) in enumerate(zip(VC, VZ)):
    if i == 0:                       # (its hip-end corner is the hip's own corner cell)
        p.floor("B", cx - 1, cy - 1, cx + 2, cy + 1, vz, "vertebra 1")
        p.floor("B", cx - 1, cy + 1, cx + 1, cy + 2, vz)
    else:
        p.floor("B", cx - 1, cy - 1, cx + 2, cy + 2, vz, "vertebra %d" % (i + 1))
    for q in ((cx + 1, cy - 1), (cx, cy), (cx - 1, cy + 1)):   # the spines: a ridge across the way, its anti-diagonal
        back.append((q[0], q[1], (BACK_D0 - q[0] - q[1]) // 2))
BACK_PER, BACK_ON, BACK_STEP, BACK_SEED = 128, int(os.environ.get("SPINE_ON", 44)), int(os.environ.get("SPINE_STEP", 14)), 64
wave(back, BACK_PER, BACK_ON, BACK_STEP, seed=BACK_SEED)
GAPS = [(cx - 2, cy - 2) for cx, cy in VC]   # the void cell on the way head-ward of each vertebra

# 3. THE LOW ROAD: the flank's scales, steel's --------------------------------------------------------------
# REFINED: an L round the back's right - up the screen from the hip, then along to the withers.  Steel never
# leaves the ground, so its road may lie along the axes
ZF = ZB - 2
ZW = ZB + 1                          # the withers: level with vertebra 3
p.pad("steel", 37, 41)
p.ramp("F", "y", 36, 36, 38, 40, ZF, ZB, "down from the hip, 2 wide")
p.floor("F", 36, 27, 38, 36, ZF, "the FLANK, 2 wide: the scales, up the screen...")
p.floor("F", 29, 27, 36, 29, ZF, "...and along to the withers")
p.wall(36, 26, 38, 27, ZF + 1, col=BONE, note="the flank's corner: steel up the screen is too heavy to turn on one tile")
CLAWS = (30, 34)                     # the bare stripes, and a claw off the edge beside each
p.spikes(36, 29, 38, 36)
p.spikes(35, 27, 38, 29)
p.spikes(31, 27, 34, 29)
p.spikes(29, 27, 30, 29)
for x in CLAWS:
    p.floor("K", x, 30, x + 1, 31, ZF + 1, "a claw (a magnet's post) off the edge")
    p.magnet(x, 30, "-y", rng=3, strength=6)   # REFINED from 10: steel held on its way crosses, steel at rest on the near row is dragged off
p.ramp("F", "x", 23, 27, 29, 29, ZW, ZF, "up to the withers, 2 wide")
p.pad("rubber", 22, 27)

# 4. THE WITHERS and THE RIGHT WING ------------------------------------------------------------------------
p.floor("N", 19, 24, 23, 29, ZW, "the withers, 4 x 5: the last step of the back is its corner (22, 28)")
p.cut(19, 28, "left")
p.wall(18, 24, 19, 29, ZW + 1, col=BONE, note="the withers' far ridge: the run off the back lands deep and rolls")
ZU = ZB + 3
p.floor("N", 19, 21, 23, 24, ZU, "the upper shoulder: the neck's foot, 2 units up")
# the right wing BEATS (timed): its root is the lift from the withers to the neck's foot
plate(23, 23, 27, 25, ZW + 1, "-", period=128, flat=16)
p.wall(23, 22, 27, 23, ZU + 0.5, col=BONE, note="the wing's leading bone: a ball rides up against it")   # REFINED (a rail on a see-saw is not kept)
p.floor("W", 27, 23, 29, 25, ZW, "the right wing's tip perch")
p.life(28, 24)
# REFINED: the membranes (fixed slopes under the right wing) and the whole LEFT wing (a weight see-saw out to an
# hourglass) are gone: the one-part limit (SPINE.md section 9).  The left wing was optional, the membranes art
p.flag(21, 21, name="flag 1: before the neck")
p.guard(19, 23, 22, 24, sides=["+y"])   # REFINED: three tiles (its end post at the wing stopped a ball the wing had lifted)
#           # a gust rolls the ball back to here, not off the shoulder

# 5. THE NECK: three ramps and two landings up into the breath -----------------------------------------------
p.ramp("N", "y", 20, 19, 22, 21, ZU + 1, ZU, "neck ramp 1")
p.floor("N", 20, 17, 22, 19, ZU + 1, "landing A: out of the breath (REFINED: its alcove is gone)")
p.ramp("N", "y", 20, 15, 22, 17, ZU + 2, ZU + 1, "neck ramp 2")
p.floor("N", 20, 13, 22, 15, ZU + 2, "landing B")
p.floor("N", 19, 13, 20, 15, ZU + 2, "its alcove")
p.wall(19, 12, 20, 13, ZU + 3.5, col=BONE, note="a neck plate")
p.wall(22, 13, 23, 15, ZU + 2.5, col=BONE, note="a neck ridge opposite the alcove (REFINED: a ball out of it rolled off the landing)")
p.ramp("N", "y", 20, 11, 22, 13, ZU + 3, ZU + 2, "neck ramp 3")
ZH = ZU + 3
GUST = (64, 64)                      # the breath: blowing 1.2 s, a lull of 1.2 s
BREATH = 9                           # REFINED from 14, gust 80 48: no lull took a ball up ramp 2 or 3 at all; at 10
                                     # NO TRAP from the start stopped at landing A (SPINE.md section 3)

# 6. THE HEAD, laid back along the neck: the snout and its nostrils, the jaws, the crown, the horns ----------
p.floor("H", 19, 7, 23, 11, ZH, "the snout, 4 wide")
p.blower(20, 10, "+y", (20, 11, 20, 16), BREATH, gust=GUST, flag=True)       # the nostrils: the BREATH
p.blower(21, 10, "+y", (21, 11, 21, 16), BREATH, gust=GUST, flag=True)
p.flag(21, 9, name="flag 2: before the jaws")
for y in (8, 7):                     # the teeth: two rows, in unison
    for x in (19, 20, 21, 22):
        pop(x, y, 128, 80, 64)          # REFINED: seed 64 (0: the route met them shut and Hopped them)
p.wall(18, 7, 19, 8, ZH + 1.5, col=BONE, note="a fang")
p.wall(23, 7, 24, 8, ZH + 1.5, col=BONE, note="a fang")
p.floor("H", 17, 3, 25, 7, ZH, "the crown, 8 x 4")
p.cut(17, 3, "up")
p.cut(24, 3, "right")
p.cut(17, 6, "left")
p.cut(24, 6, "down")
p.wall(18, 3, 19, 4, ZH + 2, col=HORN, note="a horn (REFINED: 2 units, not 5)")
p.wall(23, 3, 24, 4, ZH + 2, col=HORN, note="a horn")
p.cup(23, 5)   # REFINED: one in from the crown's edge (the selfcheck's w4 report reads the cup's four neighbours)
p.exit("EXIT: the dragon's eye")

if FLOAT:
    p.float_all(3, 3, 60, 60)

# the clocks: the PICK is `wake`, the dragon's EYE that OPENS as the time goes - shut at the tail, half open at the withers,
# wide at the head, where it is the "other eye" beside the cup (spine/CLOCKS.md; its frames are drawn, priced and
# checked in spine/clocks/frames.py).  A clock frame is code in tools/bbcourse.py, which an art step may not change,
# so the frames are named here THE MOMENT the tool knows them (CLOCKS.md, "Tool support"); until then the course
# ships the tool's crystal.  `--wake` forces the names (a file that compiles only once they are in).  The file's
# order is the route's.  No clock moved for the art.
CLOCK_FRAMES = ("wake0", "wake1", "wake2")


def _frames():
    if "--wake" in sys.argv:
        return CLOCK_FRAMES
    try:
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import bbcourse as B
        return CLOCK_FRAMES if all(f in B.CLOCK_STYLES for f in CLOCK_FRAMES) else (None,) * 3
    except Exception:
        return (None,) * 3


_FR = _frames()
p.clock(41, 42, ZB, "tail", own_tile=True, frame=_FR[0])
p.clock(19, 26, ZW, "withers", frame=_FR[1])
p.clock(17, 5, ZH, "head", frame=_FR[2])
sys.path.insert(0, HERE)
try:                                 # the art step's file (spine/art.py): its decals, when there
    import art as ART                # noqa: E402
except ImportError:
    ART = None
if ART:
    p.comment("ART (docs/plans/bonanza-courses/spine/art.py draws the files and places them: spine/ART.md)")
    for _ln in ART.lines():
        p.raw(_ln)

p.route = [(43.5, 45.5), (42.6, 45.5), (42.4, 43.5), (39.5, 43.5), (38.5, 44.5),
           (32.5, 38.5), (30.5, 36.5), (29.5, 35.5), (28.5, 34.5), (26.5, 32.5), (25.5, 31.5),
           (24.5, 30.5), (22.5, 28.5), (21.5, 25.5), (22.5, 24.5), (23.6, 24.5), (23.6, 23.5), (22.5, 23.5),
           (21, 22), (21, 20.5), (21, 18), (20.5, 13.5), (19.5, 13.5), (20.5, 13.5),
           (20.5, 12), (21, 9.5), (20.5, 7.5), (21.5, 6),
           (23.5, 5.5)]   # REFINED: the route shelters in the alcove (landing B holds no ball through a gust)
p.arcs |= {("main", i) for i in range(1, len(p.route))                      # the Hops: each gap, on the diagonal
           if p.route[i - 1][0] - p.route[i][0] == 2 and p.route[i - 1][1] - p.route[i][1] == 2}
p.branches["SCALE"] = [(36.5, 43.5), (37.5, 41.5), (37, 38), (37, 31), (36.5, 28), (34.5, 27.6), (32.5, 28.3), (30.5, 27.6),
                        (22.5, 27.5), (21.5, 25.5)]   # (no way on the ramp up: steel slowed there cannot climb it)

p.beat(41.5, 44.5, "The lesson", "Start on the tip of the tail. The spines up its middle rise and sink in a "
       "slow wave from tail to head: watch it pass, then cross behind it.")
p.beat(31.5, 37.5, "The back", "Three vertebrae up the screen, a gap between each, and a faster wave. Hop along behind it, or "
       "wait on a bare tile and let it pass. A fall is the void, or the scales.", z=ZB + 1)
p.beat(36.5, 42.5, "The fork at the hip", "A steel pad heads the low road. Steel cannot hop the gaps, but it "
       "walks the SCALES of the flank: fixed spikes that pop any other ball. Slow and sure.", z=ZB)
p.beat(32.5, 28, "The claws", "Two bare stripes in the scales, and off the edge beside each a claw: a magnet "
       "that drags steel toward the drop. Cross them at speed.", z=ZF)
p.beat(25.5, 24, "The wingbeat", "The right wing beats on a timer. Roll onto its root while it is down and it "
       "lifts the ball two units to the neck's foot. Ride it out to the tip for a heart, if you dare.", z=ZB + 2)
p.beat(21, 16, "The breath", "The nostrils blow a hard gusting headwind down the neck. Climb in the lulls and "
       "sit out each gust in an alcove behind a neck plate.", z=ZU + 1.5)
p.beat(20.5, 7.5, "The jaws", "Two rows of teeth snap shut together across the mouth. Time the bite.", z=ZH)
p.beat(23.5, 5.5, "The hoard", "The cup is the dragon's eye, off to one side under the horns: turn to it. The "
       "other eye is the clock.", z=ZH)


# ---- the places measure.py reads ------------------------------------------------------------------------------
LESSON_X = 43                        # the lesson's three lanes, across (LESSON_X, 43 - 45)
LESSON_Y = 44                        # its spine row
HIP = (34, 40)                       # the hip's corner: the back's way starts here, up the diagonal (-x and -y at once)
LANDING = (22, 28)                   # the back's last landing: the withers' corner
STEEL_PAD = (37, 41)
FLANK_Y = (29, 35)                   # the flank's run up the screen (x 36 - 37), then along y 27 - 28 to the withers
LOW_Y = 28                           # the near row of the run along
CLAW_Y = 30
WING_ROOT = (23, 24)
NECK_Y1 = 24
FLAG1, FLAG2 = (21, 21), (21, 9)
LANDINGS = ((21, 17), (20, 13))
SNOUT_Y1 = 11
TEETH_Y = (8, 7)
JAW_ON = 80
ALCOVES = ((19, 13),)


ZONE_OUT = 4


def reach_cells(p):
    """the cells the compiler's REACH holds (a quick compile: no occluders, no picture) - a `noocclude` cell
    outside it does nothing, and the tool says so (SPEC.md 142.53.1).  regat/sketch.py's"""
    import tempfile
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import bbcourse as B
    held = B.PIC_NOPLAN
    B.PIC_NOPLAN = True
    try:
        with tempfile.TemporaryDirectory() as d:
            f = os.path.join(d, "spine.bbc")
            emit(f, nooccl=False)
            c = B.compile_course(open(f).read(), fname=f, occluders=False)
    finally:
        B.PIC_NOPLAN = held
    return {(rc.wx, rc.wy) for rc in c.reach}


def noocclude(p):
    """SPEC.md 142.53, regat/sketch.py's noocclude() taken as it is: `noocclude` on the void within 3 cells of
    the course that NO FALL REACHES - the band the tool cuts occluders for, less the fall zone of every open
    edge (ZONE_OUT cells out, as many to each side as it is out, at most 2).  A rail is a wall at every
    height, so the void behind the tail's rails holds no ball; every open edge (the back, the flank, the wing,
    the neck, the head) keeps its masks"""
    floors = set(p.cells)
    goals = {(x, y) for x0, y0, x1, y1, _z, _e, _h in p.goals for x in range(x0, x1) for y in range(y0, y1)}
    stand = floors - goals
    railed = p.rail_edges()
    zone = set()
    for (x, y) in stand:
        for side, (a, b) in DIRV.items():
            n = (x + a, y + b)
            if n in floors or n in p.walls or ((x, y), side) in railed:
                continue
            for i in range(0, ZONE_OUT):
                w = min(i + 1, 2)
                for j in range(-w, w + 1):
                    zone.add((n[0] + a * i - b * j, n[1] + b * i + a * j))
    band = {(x + i, y + j) for (x, y) in floors | set(p.walls) for i in range(-3, 4) for j in range(-3, 4)}
    band -= floors | set(p.walls)
    d = [x - y for (x, y) in floors | set(p.walls)]
    band = {(x, y) for (x, y) in band if min(d) - 2 <= x - y <= max(d) + 1}   # inside the picture's width
    solid = floors | set(p.walls)
    front = {(x, y) for (x, y) in band if any((x + i, y + j) in solid for i in range(4) for j in range(4) if i or j)}
    cells = (band - zone) & reach_cells(p) & front       # (something must stand in front of a ball there)
    rows = {}
    for (x, y) in sorted(cells):
        rows.setdefault(y, []).append(x)
    runs = []
    for y in sorted(rows):
        xs = rows[y]
        s0 = prev = xs[0]
        for x in xs[1:] + [None]:
            if x is None or x != prev + 1:
                runs.append((s0, prev + 1, y))
                s0 = x
            prev = x
    rects, open_ = [], {}
    for x0, x1, y in runs:
        k = (x0, x1)
        if k in open_ and open_[k][1] == y:
            open_[k][1] = y + 1
        else:
            if k in open_:
                rects.append((x0, open_[k][0], x1, open_[k][1]))
            open_[k] = [y, y + 1]
    rects += [(k[0], v[0], k[1], v[1]) for k, v in open_.items()]
    return ["# the cells no ball is in (SPINE.md section 9): the void no fall reaches"] + \
        ["noocclude rect %d %d %d %d" % r for r in sorted(rects, key=lambda r: (r[1], r[0]))]


def back_seed(x, y):
    """the seed of the back's spine at (x, y)"""
    for (px, py, per, on, seed) in POPS:
        if (px, py) == (x, y):
            return seed
    raise KeyError((x, y))


def sheet():
    """the prototype kit's sheet of the course as it stands (the engine's own picture), into build/"""
    work = os.path.join(ROOT, "build", "bzproto", "spine-refined")
    os.makedirs(work, exist_ok=True)
    bbc = os.path.join(work, "spine.bbc")
    emit(bbc)
    pic, meta = p.picture(bbc, work)
    p.sheet(pic, meta, os.path.join(work, "sheet.png"))
    print("sheet: %s" % os.path.join(work, "sheet.png"))


def emit(out, nooccl=True):
    p.head = p.make_head()
    held = p.route, p.branches, list(p.lines)
    if nooccl:
        p.lines += noocclude(p)
    p.route = [(q[0], q[1]) for q in p.route]
    p.branches = {n: [(q[0], q[1]) for q in r] for n, r in p.branches.items()}
    try:
        p.bbc(out, force=True)
    finally:
        p.route, p.branches, p.lines = held


if __name__ == "__main__":
    if sys.argv[1:2] == ["--bbc"]:
        out = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else \
            os.path.join(ROOT, "apps", "bonanza", "courses", "spine.bbc")
        if os.path.exists(out) and "--force" not in sys.argv:
            sys.exit("sketch.py: %s exists; --force to re-emit it" % out)
        emit(out)
        print("wrote %s; the route %.0f tiles%s" % (out, p.route_tiles(p.route), "".join(
            "; %s %.0f" % (n, p.route_tiles(r)) for n, r in p.branches.items())))
    elif "--sheet" in sys.argv:
        sheet()
    elif "--pics" in sys.argv:
        o = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else HERE
        p.iso(os.path.join(o, "iso.png"))
        p.plan(os.path.join(o, "plan.png"))
        print("wrote %s and %s" % (os.path.join(o, "iso.png"), os.path.join(o, "plan.png")))
    else:
        print(__doc__)
