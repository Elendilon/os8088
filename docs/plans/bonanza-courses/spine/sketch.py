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
  - a see-saw's plate slopes half a unit a tile whatever its length (SPEC.md 141.42.2), so `plate` lays the
    overlay's heights by that rule (the kit's own draws every plate a unit either way).
"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "protos"))
import protokit
from protokit import Proto

ORIGIN = None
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


# 1. THE TAIL: a spade at the tip, a curl, then a body three wide that rolls up and down ----------------------
ZT = 3
p.half("T", "right", 19, 45, ZT)     # the spade: an arrowhead of six diagonals, its point down the screen
p.half("T", "right", 20, 46, ZT)
p.half("T", "right", 21, 47, ZT)
p.half("T", "up", 24, 45, ZT)
p.half("T", "up", 23, 46, ZT)
p.half("T", "up", 22, 47, ZT)
p.floor("T", 20, 45, 24, 46, ZT, "the tail's spade: the start")
p.floor("T", 21, 46, 23, 47, ZT)
p.start = (21, 46)
p.floor("T", 21, 38, 23, 45, ZT, "leg G, 2 wide: up the inside of the curl")
p.cut(21, 38, "up")
p.floor("T", 23, 38, 29, 40, ZT, "leg F, 2 wide: across its top")
p.cut(28, 38, "right")
p.floor("T", 27, 40, 29, 50, ZT, "leg E, 2 wide: down its outside")
p.floor("T", 27, 50, 31, 53, ZT, "leg D, 3 wide: the lesson")
p.ramp("T", "x", 31, 50, 33, 53, ZT, ZT - 1, "...dips")
p.floor("T", 33, 50, 39, 53, ZT - 1, "...to the bend")
p.cut(27, 52, "left")
p.guard(36, 50, 39, 52, sides=["+x"])          # the one kind rail of the tail: outside the first bend
p.cut(38, 52, "down")
p.ramp("T", "y", 36, 48, 39, 50, ZT + 1, ZT - 1, "leg C climbs")
p.floor("T", 36, 41, 39, 48, ZT + 1, "leg C, the slalom")
p.cut(36, 41, "up")
p.floor("T", 39, 41, 40, 44, ZT + 1)
p.ramp("T", "x", 40, 41, 42, 44, ZT + 1, ZT, "leg B dips")
p.floor("T", 42, 41, 47, 44, ZT, "leg B")
p.cut(46, 43, "down")
p.floor("T", 44, 40, 47, 41, ZT)
p.ramp("T", "y", 44, 38, 47, 40, ZT + 2, ZT, "leg A climbs to the hip")
p.floor("T", 44, 35, 47, 38, ZT + 2, "leg A")
ZB = ZT + 2                          # the hip, the spine's ends, the withers
p.floor("T", 45, 34, 46, 35, ZB, "the waist: one tile, the flag")
p.flag(45, 34, name="flag 0: before the back")
# the lesson's spines: the middle row, a slow wave (a tile every 32 steps: 1.7 tiles a second)
t = [(27 + i, 51, i) for i in (2, 3, 6, 7, 8, 9, 10)] + [(37, 50, 11)] + \
    [(37, 47 - i, 14 + i) for i in range(6)] + [(38, 42, 20), (39, 42, 21)] + \
    [(42 + i, 42, 24 + i) for i in range(4)] + [(45, 41, 28), (45, 40, 29), (45, 37, 32), (45, 36, 33)]
wave(t, 256, 96, 32)
p.wall(38, 47, 39, 48, ZT + 2.5, col=BONE, note="a tail plate: the right lane is shut")
p.wall(36, 44, 37, 45, ZT + 2.5, col=BONE, note="a tail plate: the left lane is shut")

# 2. THE HIP and THE BACK: six vertebrae, a gap between each, a faster wave ----------------------------------
p.floor("B", 43, 28, 47, 34, ZB, "the HIP, 4 x 6")
p.cut(46, 28, "right")
p.cut(46, 33, "down")
p.cut(43, 28, "up")
VZ = [ZB + 0.25 * i for i in range(6)]   # REFINED: every gap steps UP a quarter unit, head-ward (SPINE.md section 3:
                                     # steel crossed a LEVEL 1-tile gap on 2 of 90 presses and a DOWNWARD half unit on
                                     # 6 - 90; a quarter UP, on none; rubber's held Hop on 24 - 54 of 90)
VX = [40, 36, 32, 28, 24, 20]
back = []
for i, (vx, vz) in enumerate(zip(VX, VZ)):
    p.floor("B", vx, 29, vx + 3, 31, vz, "vertebra %d" % (i + 1))
    for k in range(3):
        back.append((vx + k, 29, 43 - (vx + k)))
    back.append((vx + 1, 30, 43 - (vx + 1)))
BACK_PER, BACK_ON, BACK_STEP, BACK_SEED = 128, int(os.environ.get("SPINE_ON", 44)), int(os.environ.get("SPINE_STEP", 10)), 64
wave(back, BACK_PER, BACK_ON, BACK_STEP, seed=BACK_SEED)
# REFINED: a tile every 10 steps (5.5 tiles a second: a rolling rubber ball's own pace with its Hops), so a ball that
# sets off just behind the wave SURFS it the length of the back (SPINE.md section 3: 36 of 64 phases); at the
# prototype's 20 the wave was half the ball's pace, it caught the band ahead and no phase got through unstopped
ZL = ZB + 1.5                        # the last step: a quarter over vertebra 6, then down to the withers
p.ramp("N", "x", 16, 29, 19, 31, ZB, ZL, "the last step: a ramp down onto the withers")

# 3. THE LOW ROAD: the flank's scales, steel's --------------------------------------------------------------
ZF = ZB - 2
p.pad("steel", 43, 32)
p.ramp("F", "x", 39, 32, 43, 33, ZF, ZB, "down from the hip, 1 wide")
p.floor("F", 20, 31, 39, 33, ZF, "the FLANK, 2 wide: the scales")
p.spikes(20, 31, 27, 33)
p.spikes(28, 31, 33, 33)
p.spikes(34, 31, 39, 33)
p.floor("K", 27, 34, 28, 35, ZF + 1, "a claw (a magnet's post) off the edge")
p.floor("K", 33, 34, 34, 35, ZF + 1, "a claw")
p.magnet(27, 34, "-y", rng=3, strength=6)   # REFINED from 10: steel held -x crosses, steel at rest on the near row is dragged off
p.magnet(33, 34, "-y", rng=3, strength=6)   # REFINED from 10: steel held -x crosses, steel at rest on the near row is dragged off
p.ramp("F", "x", 16, 32, 20, 33, ZB, ZF, "up to the withers, 1 wide")
p.pad("rubber", 15, 32)

# 4. THE WITHERS, THE TORSO and THE WINGS -------------------------------------------------------------------
p.floor("N", 12, 24, 16, 33, ZB, "the withers and the torso, 4 x 9")
p.cut(12, 32, "left")
ZU = ZB + 3
p.floor("N", 12, 21, 16, 24, ZU, "the upper shoulder: the neck's foot, 3 units up")
# the right wing BEATS (timed): its root is the lift from the torso to the neck's foot
plate(16, 23, 22, 25, ZB + 1.5, "-", period=128, flat=16)
p.wall(16, 22, 22, 23, ZU + 0.5, col=BONE, note="the wing's leading bone: a ball rides up against it")   # REFINED (a rail on a see-saw is not kept)
p.ramp("W", "x", 16, 25, 21, 26, ZB, ZB + 2.5, "its membrane: fixed slopes (two plates may not share a block)")
p.ramp("W", "x", 16, 26, 20, 27, ZB, ZB + 2)
p.ramp("W", "x", 16, 27, 18, 28, ZB, ZB + 1)
p.floor("W", 22, 23, 24, 25, ZB, "the right wing's tip perch")
p.life(23, 24)
# the left wing is a weight see-saw: it tips down under the ball to its perch
plate(6, 23, 12, 25, ZB + 1.5, "+")
p.ramp("W", "x", 7, 25, 12, 26, ZB + 2.5, ZB, "its membrane")
p.ramp("W", "x", 8, 26, 12, 27, ZB + 2, ZB)
p.ramp("W", "x", 10, 27, 12, 28, ZB + 1, ZB)
p.floor("W", 4, 23, 6, 25, ZB, "the left wing's tip perch")
p._use("pickups")                    # (the kit's pickup() trips on its own glyph: the statement, raw)
p.raw("prop hourglass 4 23")
p.flag(14, 21, name="flag 1: before the neck")
p.guard(12, 23, 15, 24, sides=["+y"])   # REFINED: x 12 - 14 (its end post at x 16 stopped a ball the wing had lifted)
#           # a gust rolls the ball back to here, not off the shoulder

# 5. THE NECK: three ramps and two landings up into the breath -----------------------------------------------
p.ramp("N", "y", 13, 19, 15, 21, ZU + 1, ZU, "neck ramp 1")
p.floor("N", 13, 17, 15, 19, ZU + 1, "landing A")
p.floor("N", 15, 17, 16, 19, ZU + 1, "its alcove")
p.wall(15, 16, 16, 17, ZU + 2.5, col=BONE, note="a neck plate")
p.ramp("N", "y", 13, 15, 15, 17, ZU + 2, ZU + 1, "neck ramp 2")
p.floor("N", 13, 13, 15, 15, ZU + 2, "landing B")
p.floor("N", 12, 13, 13, 15, ZU + 2, "its alcove")
p.wall(12, 12, 13, 13, ZU + 3.5, col=BONE, note="a neck plate")
p.ramp("N", "y", 13, 11, 15, 13, ZU + 3, ZU + 2, "neck ramp 3")
ZH = ZU + 3
GUST = (64, 64)                      # the breath: blowing 1.2 s, a lull of 1.2 s

# 6. THE HEAD, laid back along the neck: the snout and its nostrils, the jaws, the crown, the horns ----------
p.floor("H", 12, 7, 16, 11, ZH, "the snout, 4 wide")
p.blower(13, 10, "+y", (13, 11, 13, 20), 10, gust=GUST, flag=True)       # the nostrils: the BREATH
p.blower(14, 10, "+y", (14, 11, 14, 20), 10, gust=GUST, flag=True)   # REFINED from 14, gust 80 48: no lull took a ball up a ramp (SPINE.md section 3)
p.flag(14, 9, name="flag 2: before the jaws")
for y in (8, 7):                     # the teeth: two rows, in unison
    for x in (12, 13, 14, 15):
        pop(x, y, 128, 80, 0)
p.wall(11, 7, 12, 8, ZH + 1.5, col=BONE, note="a fang")
p.wall(16, 7, 17, 8, ZH + 1.5, col=BONE, note="a fang")
p.floor("H", 10, 3, 18, 7, ZH, "the crown, 8 x 4")
p.cut(10, 3, "up")
p.cut(17, 3, "right")
p.cut(10, 6, "left")
p.cut(17, 6, "down")
p.wall(11, 3, 12, 4, ZH + 5, col=HORN, note="a horn")
p.wall(16, 3, 17, 4, ZH + 5, col=HORN, note="a horn")
p.cup(17, 5)
p.exit("EXIT: the dragon's eye")

if FLOAT:
    p.float_all(3, 3, 60, 60)

p.clock(29, 46, ZT, "tail", own_tile=True)
p.clock(46, 30, ZB, "hip")
p.clock(12, 30, ZB, "withers")
p.clock(10, 5, ZH, "head")

p.route = [(22, 46.5), (22, 39), (28, 39), (28, 50.5), (31, 50.5), (36.5, 50.6), (36.5, 46), (37.5, 45.4), (38.5, 44.6),
           (38.5, 41.6), (44.5, 41.5), (44.5, 36), (45.5, 34.5), (45.5, 31), (43.5, 30.5),
           (40.5, 30.5), (38.5, 30.5), (36.5, 30.5), (34.5, 30.5), (32.5, 30.5), (30.5, 30.5), (28.5, 30.5),
           (26.5, 30.5), (24.5, 30.5), (22.5, 30.5), (20.5, 30.5), (18.5, 30.5),
           (14.5, 30.5), (14.5, 25.5), (15.5, 24.5), (16.6, 24.5), (16.6, 23.5), (15.5, 23.5), (14, 22), (14, 20.5),
           (14, 18), (14, 14), (14, 11.5), (14, 9.5), (13.5, 7.5), (14.5, 6), (17.5, 5.5)]
p.arcs |= {("main", i) for i in (16, 18, 20, 22, 24, 26)}
p.branches["SCALE"] = [(45.5, 31), (43.5, 32.5), (39, 32.5), (36, 32.3), (33.5, 31.6), (30.5, 32.3), (27.5, 31.6),
                        (23, 32.4), (20.2, 32.5), (16, 32.5), (15.5, 32.5), (14.5, 30.5)]

p.beat(22, 42, "The tail", "Start on the spade at its tip and run the curl. The body rolls up and down under "
       "you all the way to the hip.")
p.beat(32, 51.5, "The lesson", "The spines down the middle rise and sink in a slow wave that runs from tail to "
       "head. A safe lane either side: watch it pass.")
p.beat(37.5, 45.5, "The slalom", "Two tail plates shut a lane each, so the spine row has to be crossed once: "
       "go just behind the wave.")
p.beat(41.5, 29.5, "The back", "Six vertebrae, a gap between each, and a faster wave. Hop along behind it, or "
       "wait on a bare tile and let it pass. A fall is the void, or the scales.", z=ZB + 1)
p.beat(43.5, 32.5, "The fork at the hip", "A steel pad heads the low road. Steel cannot hop the gaps, but it "
       "walks the SCALES of the flank: fixed spikes that pop any other ball. Slow and sure.", z=ZB)
p.beat(30.5, 32.5, "The claws", "Two bare stripes in the scales, and off the edge beside each a claw: a magnet "
       "that drags steel toward the drop. Cross them at speed.", z=ZF)
p.beat(18.5, 24, "The wingbeat", "The right wing beats on a timer. Roll onto its root while it is down and it "
       "lifts the ball three units to the neck's foot. Ride it out to the tip for a heart, if you dare.", z=ZB + 2)
p.beat(8.5, 24, "The other wing", "A weight see-saw: it tips down under the ball to a perch with an hourglass, "
       "and tips back to bring it home.", z=ZB + 2)
p.beat(14, 16, "The breath", "The nostrils blow a hard gusting headwind down the neck. Climb in the lulls and "
       "sit out each gust in an alcove behind a neck plate.", z=ZU + 1.5)
p.beat(13.5, 7.5, "The jaws", "Two rows of teeth snap shut together across the mouth. Time the bite.", z=ZH)
p.beat(17.5, 5.5, "The hoard", "The cup is the dragon's eye, off to one side under the horns: turn to it. The "
       "other eye is the clock.", z=ZH)


# ---- the places measure.py reads ------------------------------------------------------------------------------
LESSON_Y = 51
BACK_Y = 30                          # the vertebrae's bare lane: (vx, 30) and (vx + 2, 30) bare, (vx + 1, 30) a spine
HIP_X = 44
LAST_STEP_X1 = 19                    # the last step onto the withers is x 16 - 18
WITHERS_X = 15
LOW_Y = 32
FLANK_X1 = 39
CLAWS = (27, 33)
CLAW_Y = 34
WING_ROOT = (16, 24)
NECK_Y1 = 24
FLAG1, FLAG2 = (14, 21), (14, 9)
SNOUT_Y1 = 11
TEETH_Y = (8, 7)
JAW_ON = 80
ALCOVES = ((15, 17), (12, 13))


def back_seed(x, y=BACK_Y):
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


def emit(out):
    p.head = p.make_head()
    held = p.route, p.branches
    p.route = [(q[0], q[1]) for q in p.route]
    p.branches = {n: [(q[0], q[1]) for q in r] for n, r in p.branches.items()}
    try:
        p.bbc(out, force=True)
    finally:
        p.route, p.branches = held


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
    else:
        print(__doc__)
