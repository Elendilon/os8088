#!/usr/bin/env python3
"""MOUNT CINDER's art (CINDR.md section 17; ART.md beside this file is the write-up, CLOCKS.md the clocks).  Host
only; nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE, and the `.bba` files
it writes (apps/bonanza/courses/cindr_*.bba) are committed.  sketch.py imports lines(), so a re-emitted course
keeps them.

    python3 docs/plans/bonanza-courses/cindr/art.py              write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/cindr/art.py --check      ...and compile the course: every line is in it,
                                                                 no piece covers a place the play needs, and the
                                                                 sizes (the 8-byte identity form too) with the
                                                                 clocks as the course names them AND with the
                                                                 clock study's pick (clocks/frames.py's `cone`)
                                                                 installed in this process
        [--log DEMO ...]                                         ...and the guide's run checks and the visibility
                                                                 audit on each log, both ways
    python3 docs/plans/bonanza-courses/cindr/art.py --png OUT    ...and OUT/picture-cga.png, picture-herc.png and
                                                                 OUT/art-pieces.png (each piece, both cards)
    python3 docs/plans/bonanza-courses/cindr/art.py --price      what each piece costs alone

Take every number with BB_CACHE=0 (set here): the compile cache keys neither .bba files nor scratch frames.

Every line is in the WORLD form (SPEC.md 141.58.89): pixels of the course's own projection, a cell's corner (a, b)
at height z at (16 (a - b), 8 (a + b) - 8 z), so the pieces stay put whatever `origin` does.  The inks are the
course's, by index: `palette 0 dim`, so 0 black, 1 dim green, 2 dim red, 3 BROWN (the brightest ink it has); on
the Hercules 1 and 2 are one grey checker, so every form is carried by 3 (white there) and black as well.

The pieces are PAINT (SPEC.md 141.23.2): no mask, no record, a block of picture for each 8 x 8 they change.  None
lies on a prop's tile (the pads, the blowers and their air, the flags, the clocks, the lava, the cracks)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402  (C dim green, M dim red, W brown)

A.PALS[0] = ((0, 0, 0), (0, 170, 0), (170, 0, 0), (170, 85, 0))      # palette 0 dim
PAL = 0

# the places the play needs (cindr.bbc), with the floor height each stands on - --check refuses a piece on one:
# the pads, the flags, the clocks' tiles, the two thermals (the blower and its air) and the cup
KEEP_CLEAR = [((31, 18), 5), ((29, 26), 5), ((30, 26), 5), ((23, 29), 5), ((20, 29), 5), ((24, 28), 8),
              ((25, 25), 11), ((27, 32), 3), ((32, 18), 5), ((27, 29), 5), ((24, 26), 11), ((22, 41), 1),
              ((28, 23), 8), ((42, 33), 0), ((21, 29), 5), ((22, 29), 5), ((27, 24), 8), ((27, 25), 8),
              ((41, 30), 0), ((30, 19), 5), ((29, 19), 5)]


def sheet():
    return A.Sheet(0, 0)


# ---- the BALLS' MARKS: which ball each hazard is a floor for, painted where the player meets it ------------------
# The course's one idea is THE MOUNTAIN SORTS THE BALLS (CINDR.md): the lava is steel's, the thermals glass's.  The
# pads draw the ball they make, but not what it is FOR; these discs lie on the tile in front of each hazard and say
# it with the ball itself.  A disc on the floor, not a standing sign: a ball rolls over every one of these tiles.
def steel_disc(u, v):
    """a STEEL ball: black, a bright glint and a dim-green sheen beside it to its upper left"""
    du, dv = u - 0.5, v - 0.5
    r2 = (du * du + dv * dv) / 0.38 ** 2
    if r2 > 1.0:
        return None
    lit = du + dv                                     # the light from the upper left (u and v small)
    g = (du + 0.17) ** 2 + (dv + 0.17) ** 2           # the glint's distance
    if g < 0.006:
        return W                                      # the glint
    if g < 0.02:
        return C                                      # the sheen round it
    if r2 > 0.8 and lit < -0.3:
        return W                                      # the rim catching the light
    return K


def glass_mark(u, v):
    """a GLASS ball (a black ring lined bright, the floor through it, a glint) with an arrow UP the screen out of
    it: glass rises here"""
    du, dv = u - 0.64, v - 0.64                       # the ball toward the tile's near corner
    r2 = (du * du + dv * dv) / 0.28 ** 2
    if r2 <= 1.0:
        if r2 > 0.62:
            return K                                  # the ring
        if r2 > 0.4:
            return W                                  # ...lined bright
        if (du + 0.08) ** 2 + (dv + 0.08) ** 2 < 0.004:
            return W                                  # the glint
        return None                                   # the floor seen through it
    a, b = (u + v) / 2.0, abs(u - v)                  # the arrow, from the ball's far side to the tile's far corner
    if 0.06 <= a <= 0.3:
        w = (a - 0.06) * 1.2
    elif 0.3 < a <= 0.4:
        w = 0.08
    else:
        return None
    if b <= w:
        return K
    if b <= w + 0.09:
        return W
    return None


DISCS = (("cindr_steel", (29, 18), 5, steel_disc, "the LAVA FLOW's head: a STEEL ball - only steel walks the lava"),
         ("cindr_glass1", (24, 29), 5, glass_mark, "the first THERMAL: a GLASS ball rising - only glass rides it"),
         ("cindr_glass2", (27, 26), 8, glass_mark, "the second THERMAL: a GLASS ball rising - only glass rides it"))


# ---- the pieces -> their files and `art` lines ---------------------------------------------------------------------
def pieces():
    out = []
    for name, (wx, wy), z, fn, what in DISCS:
        s = sheet()
        s.floor(wx, wy, z, fn, margin=0.0)
        out.append((name, s, "MOUNT CINDER: %s (cindr/art.py)" % what))
    return out


def lines():
    return [s.write(name, comment) + " world" for name, s, comment in pieces()]


def tile_px(wx, wy, z):
    cx, cy = 16 * (wx - wy), int(round(8 * (wx + wy) + 8 - 8 * z))
    return {(x, y) for y in range(cy - 9, cy + 9) for x in range(cx - 17, cx + 17)
            if abs(x + 0.5 - cx) / 17.0 + abs(y + 0.5 - cy) / 9.0 <= 1.0}


def sizes(B, c):
    sh = c.sstored or [c.stored]
    return {"part": len(c.cga), "ident8": B.one_part_len(c.model, 8), "blocks": len(c.blocks),
            "masks": len(c.masks), "records": len(c.records),
            "lz4": sum(B.packed_len(x, "lz4") for x in sh), "lzb": sum(B.packed_len(x, "lzb") for x in sh)}


def _B():
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    os.environ["BB_CACHE"] = "0"
    import bbcourse as B
    return B


def with_frames(B, text):
    """the course text with the clock study's pick named on its three clocks, installed in THIS process only"""
    sys.path.insert(0, os.path.join(HERE, "clocks"))
    import clockkit
    import frames as F
    if not all(n in B.CLOCK_STYLES for n, _e in F.CONCEPTS["cone"]):
        clockkit.install(B, F)
    names = iter(n for n, _e in F.CONCEPTS["cone"])
    return re.sub(r"^clock (\d+) (\d+)( frame \w+)?", lambda m: "clock %s %s frame %s" % (
        m.group(1), m.group(2), next(names)), text, flags=re.M)


def check(arts, frames=False):
    path = os.path.join(A.COURSES, "cindr.bbc")
    text = open(path).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: cindr.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    B = _B()
    if frames:
        text = with_frames(B, text)
    c = B.compile_course(text, fname=path)
    return B, c, sizes(B, c)


def price():
    """each piece alone, all, and none: the course text with `art` lines struck"""
    B = _B()
    path = os.path.join(A.COURSES, "cindr.bbc")
    text = open(path).read()
    arts = lines()
    bare = "\n".join(ln for ln in text.split("\n") if not ln.startswith("art "))
    rows = []
    for label, keep in [("no art", [])] + [(a.split()[1], [a]) for a in arts] + [("all", arts)]:
        t = bare + "\n" + "\n".join(keep) + "\n"
        c = B.compile_course(t, fname=path)
        rows.append((label, sizes(B, c)))
    base = rows[0][1]
    for label, z in rows:
        print("%-18s blocks %4d (%+d)  part %6d (%+d)  ident8 %6d (%+d)  masks %3d (%+d)  LZ4 %6d (%+d)" % (
            label, z["blocks"], z["blocks"] - base["blocks"], z["part"], z["part"] - base["part"], z["ident8"],
            z["ident8"] - base["ident8"], z["masks"], z["masks"] - base["masks"], z["lz4"], z["lz4"] - base["lz4"]))


BOXES = (("the lava flow's head", 30, 19, 5, 120, 80), ("the first thermal", 23, 29, 5, 120, 96),
         ("the second thermal", 27, 25, 8, 120, 96))


if __name__ == "__main__":
    arts = lines()
    for ln in arts:
        print(ln)
    if "--price" in sys.argv:
        price()
    if "--check" in sys.argv or "--png" in sys.argv:
        logs = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--log"]
        for fr in (False, True):
            B, c, d = check(arts, fr)
            print("art.py: %s: part %d, ident8 %d, blocks %d, masks %d, records %d, LZ4 %d, LZB %d (without the "
                  "song)" % ("the clock study's pick (cone) installed" if fr else "the course as named", d["part"],
                             d["ident8"], d["blocks"], d["masks"], d["records"], d["lz4"], d["lzb"]))
            if logs:
                print("    " + c.guide_static)
                runs = [(os.path.basename(lg), open(lg, "rb").read()) for lg in logs]
                for run in runs:                      # one at a time: a red one (SLOW's CGA G3) raises
                    try:
                        for ln in B.guide_run_checks(c, [run]):
                            print("    " + ln)
                    except B.CourseError as e:
                        print("    RED %s: %s" % (run[0], str(e).split(": ", 1)[1]))
                for nm, demo in runs:
                    print("    %s: %s" % (nm, B.visibility(c, demo=demo)[0][0]))
            if "--png" in sys.argv and fr:
                out = sys.argv[sys.argv.index("--png") + 1]
                boxes = []
                for (_cap, wx, wy, z, w, h) in BOXES:
                    cx, cy = 16 * (wx - wy) + c.x0, 8 * (wx + wy) - 8 * z + c.y0
                    boxes.append((int(cx - w // 2), int(cy - h // 2), w, h))
                print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=PAL))
                print(A.picture_png(c, out, pal=PAL))
