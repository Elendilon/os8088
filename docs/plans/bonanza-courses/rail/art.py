#!/usr/bin/env python3
"""ROUNDHOUSE JUNCTION's art (RAIL; ART.md is the write-up, CLOCKS.md the clocks): pieces of FLOOR PAINT, each a
file of its own (apps/bonanza/courses/rail_*.bba) and a line of its own in rail.bbc, which rail/sketch.py writes
from lines() here - so a re-emitted course keeps its art and any piece is struck by moving it from PIECES to
STRUCK.  Host only; nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE and the
`.bba` files it writes are committed:

    python3 docs/plans/bonanza-courses/rail/art.py            write the .bba files, print the `art` lines
    BB_CACHE=0 python3 .../rail/art.py --check                ...and compile the course: every line is in it as
                                                              printed, no piece covers a place the play needs, sizes
    BB_CACHE=0 python3 .../rail/art.py --png OUT              ...and OUT/picture-cga.png, picture-herc.png,
                                                              OUT/art-pieces.png (each piece in place, both cards)
    BB_CACHE=0 python3 .../rail/art.py --price DIR [ROWS]     the course with no art, each piece alone, all
    BB_CACHE=0 python3 .../rail/art.py --check --log DIR/BZDRAIL.BIN --log DIR/BZDRAIL-COAST.BIN
                                                              ...and the guide's run checks and the visibility
                                                              audit on each RECORDED run

Take every number with BB_CACHE=0: the tool's compile cache does not notice a changed .bba file.

Every line is in the WORLD form (SPEC.md 141.58.89): a cell's centre (wx, wy) on a floor z units up is at (16 (wx
- wy), 8 (wx + wy) + 8 - 8 z), so the pieces stay put whatever the picture's origin does.

`palette 2 ground 1`, by index: 0 is the table's dark BLUE on the CGA (every edge), 1 light CYAN, 2 light RED,
3 WHITE; on the Hercules 0 is black, 1 and 2 one grey checker, 3 white.  The track is a cyan and white chequer,
so what reads on it is RED, or a dark line with a white one beside it (bay/ART.md found the same on these inks).
Every piece here LIES ON THE FLOOR (paint has no depth, SPEC.md 141.23.2: a ball rolling over it is drawn over
it, which is right for paint on the ground) and on a tile no prop draws: nothing stands, so nothing needs the
void behind it, and no piece costs an occluder mask."""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

A.PALS[2] = ((0, 0, 170), (85, 255, 255), (255, 85, 85), (255, 255, 255))   # palette 2, bright, ground 1 (blue)
R = M                                                  # this course's name for ink 2: red

Z0, Z1, ZP, ZS = 2, 4, 8, 6.5                          # (sketch.py's) the station; the oval's back; roundhouse; sea
# the places the art must leave alone (rail.bbc, the COURSE's cells): the turntable's nine cells, the shed's
# archway and heart, every flag, the pads, the spiked track, the two drawbridges, the lever's plate, the points,
# the clocks, the start and both goals - so --check can say no piece is ON one
KEEP_CLEAR = ([((x, y), ZP) for x in (18, 19, 20) for y in (23, 24, 25)] +
              [((17, 24), ZP), ((15, 24), ZP), ((21, 24), ZP), ((19, 26), ZP), ((19, 13), ZP),
               ((11, 27), Z0), ((23, 14), Z1), ((32, 31), ZS), ((14, 30), Z0)] +
              [((x, y), Z0) for x in (10, 11) for y in (23, 24, 25)] +
              [((x, 16), Z1) for x in (33, 34)] + [((x, y), Z1) for x in (33, 34) for y in (18, 19, 20, 21)] +
              [((32, y), Z1) for y in (25, 26)] +
              [((9, 31), Z0), ((29, 10), Z1), ((38, 29), ZS), ((13, 6), ZP + 3)] +
              [((x, y), ZP + 3) for x in (11, 12) for y in (7, 8)] + [((x, y), ZS) for x in (38, 39) for y in (30, 31)])


def sheet():
    return A.Sheet(0, 0)


# ---- 1. the STUB SIGNS: which of the turntable's lines is which (the prototype's weak point, RAIL.md 12) ----------
# A NAMEBOARD on each line's first girder, painted on the deck's NEAR (+x) side face, which only the void is in
# front of and the deck's own top is behind: the Mountain line's says SUMMIT (on the girder bridge, cells (19, 19 -
# 21)), the Coast line's COAST (on the coast road and the ramp's head, (19, 26 - 27)).  A railway nameboard: white,
# dark capitals, a dark frame, sheared along the face as the face is (its columns stay upright, its rows climb a
# pixel every two columns), so it reads from the table's pivot whichever way the table points.  The face is a
# slab's side: a ball is never behind it (the deck it hangs from is above it on the screen, the void below), and
# a ball on the deck in front of it is drawn over it, as over any paint.
def _top(x, z_at):
    """the projection row of the +x face's top edge (plane X = 20) at projection column X: the deck's corner
    (20, Y) at height z_at(Y), Y = (320 - x) / 16"""
    y = (320 - x) / 16.0
    return int(math.floor(8 * (20 + y) - 8 * z_at(y)))


def nameboard(s, text, xc, z_at):
    caps = A._caps()
    w = 6 * len(text) - 1
    x0 = int(xc - w // 2)
    for x in range(x0 - 3, x0 + w + 3):
        top = _top(x, z_at)
        for j in range(1, 12):
            edge = x in (x0 - 3, x0 + w + 2) or j in (1, 11)
            s.put(x, top + j, K if edge else W)
    for i, ch in enumerate(text):                      # each capital UPRIGHT, set on the face at its own middle
        top = _top(x0 + 6 * i + 2, z_at)               # column: the line of capitals steps as the face climbs
        for r, row in enumerate(caps[ch]):
            for k, cc in enumerate(row):
                if cc == "#":
                    s.put(x0 + 6 * i + k, top + 3 + r, K)


def stubs():
    s = sheet()
    nameboard(s, "SUMMIT", 16 * (20 - 20.6), lambda y: ZP)       # cells (19, 19 - 21): (19, 22)'s face is over the table
    nameboard(s, "COAST", 16 * (20 - 27.1), lambda y: ZP - 0.5 * max(0.0, y - 27))   # (19, 26) flat, 27 the ramp
    return s


# ---- 2. the LEVEL CROSSING's box: red and white stripes on both lanes before the drawbridges --------------------
def stripes(u, v):
    """a red and white hazard band across a lane, at its -y end (where the ball meets the bridge), edged dark"""
    if not 0.08 <= v <= 0.42:
        return None
    if v < 0.13 or v > 0.37:
        return K
    return R if int((u + v) * 7.0) & 1 else W


def crossing():
    s = sheet()
    for x in (10, 11):
        s.floor(x, 26, Z0, stripes, margin=0.0)
    return s


# ---- 3. HAZARD before the spiked track: the same band across the express, where the steel ball meets the spikes --
def hazard():
    s = sheet()
    for x in (33, 34):
        s.floor(x, 17, Z1, lambda u, v: stripes(u, 1.0 - v), margin=0.0)    # its +y end: the express runs +y
    return s


# ---- the pieces -> their files and `art` lines ------------------------------------------------------------------
# The binding number is the ONE part's 8-byte identity form WITH the song (SPEC.md 141.30.4.1): 61,077 of 65,024
# before the art (RAIL.md 9), so the art has about 1,450 bytes and leaves 2,500 for the owner.
STRUCK = ()
PIECES = (("rail_stubs", stubs, "ROUNDHOUSE JUNCTION: the turntable's stub signs - a peak on the Mountain line, "
                                "waves on the Coast line (rail/art.py)"),
          ("rail_xing", crossing, "ROUNDHOUSE JUNCTION: the level crossing's red and white box (rail/art.py)"),
          ("rail_hazard", hazard, "ROUNDHOUSE JUNCTION: a hazard band before the spiked track (rail/art.py)"))


def pieces():
    return [(name, fn(), comment) for name, fn, comment in PIECES]


def lines():
    return [s.write(name, comment) + " world" for name, s, comment in pieces()]


def tile_px(wx, wy, z):
    """the picture pixels (world form) of a tile's top diamond, its border included"""
    cx, cy = 16 * (wx - wy), int(round(8 * (wx + wy) + 8 - 8 * z))
    return {(x, y) for y in range(cy - 9, cy + 9) for x in range(cx - 17, cx + 17)
            if abs(x + 0.5 - cx) / 17.0 + abs(y + 0.5 - cy) / 9.0 <= 1.0}


def sizes(B, c):
    sh = c.sstored or [c.stored]
    return {"blocks": len(c.blocks), "masks": len(c.masks), "records": len(c.records), "part": len(c.cga),
            "ident8": B.one_part_len(c.model, 8), "lz4": sum(B.packed_len(x, "lz4") for x in sh)}


SONG8 = 2238     # the song's share of the 8-byte form (the refine's 61,077 with it less 58,839 without, same file)


def check(arts):
    """the course carries every line as printed, and no piece covers a place KEEP_CLEAR names"""
    text = open(os.path.join(A.COURSES, "rail.bbc")).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: rail.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(os.path.join(A.COURSES, "rail.bbc"))
    z = sizes(B, c)
    print("art.py: ONE part %d bytes (the play compile, no song); its 8-byte identity form %d, with the song about "
          "%d (%d to spare of 65,024); %d blocks; %d occluder masks of 256, %d records; LZ4 %d without the song"
          % (z["part"], z["ident8"], z["ident8"] + SONG8, 65024 - z["ident8"] - SONG8, z["blocks"], z["masks"],
             z["records"], z["lz4"]))
    return c


def price(out, only=None):
    """the course with no art, with each piece alone and with every piece (the play compile, no song)"""
    from multiprocessing import Pool
    text = open(os.path.join(A.COURSES, "rail.bbc")).read()
    names = [n for n, _f, _c in PIECES]
    jobs = [("none", ())] + [(n, (n,)) for n in names] + [("all", tuple(names))]
    if only:
        jobs = [j for j in jobs if j[0] in only]
    os.makedirs(out, exist_ok=True)
    args = []
    for tag, keep in jobs:
        t = "\n".join(ln for ln in text.split("\n")
                      if not (ln.startswith("art rail_") and ln.split()[1][:-4] not in keep))
        path = os.path.join(out, "rail-%s.bbc" % tag)
        open(path, "w").write(t)
        args.append((tag, path))
    with Pool(2) as pool:
        rows = dict(pool.map(_price1, args))
    base = rows.get("none")
    print("%-12s %7s %6s %8s %7s %7s %6s" % ("piece", "blocks", "masks", "records", "part", "ident8", "LZ4"))
    for tag, _k in jobs:
        r = rows[tag]
        print("%-12s %7s %6s %8s %7s %7s %6s" % ((tag,) + tuple(
            ("%d" % r[k]) if (tag == "none" or base is None) else ("%+d" % (r[k] - base[k])) for k in
            ("blocks", "masks", "records", "part", "ident8", "lz4"))))
    print("(the row 'none' is absolute; the others are against it)")


def _price1(a):
    tag, path = a
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    return tag, sizes(B, B.compile_course(path))


BOXES = (((19, 23, 8), 168, 96, 0), ((10.5, 25, 2), 96, 64, 0), ((33.5, 17.5, 4), 88, 56, 0))


if __name__ == "__main__":
    arts = lines()
    if "--price" in sys.argv:
        i = sys.argv.index("--price")
        price(sys.argv[i + 1], sys.argv[i + 2].split(",") if len(sys.argv) > i + 2 and
              not sys.argv[i + 2].startswith("--") else None)
        sys.exit(0)
    for ln in arts:
        print(ln)
    if "--check" in sys.argv or "--png" in sys.argv:
        c = check(arts)
        print("art.py: rail compiles at X0 %d, Y0 %d; every piece placed, none on the play's places" % (c.x0, c.y0))
        logs = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--log"]
        if logs:                                       # the guide's run checks (G1, G3, G9 - G12, both cards) and the
            import bbcourse as B                       # visibility audit on every RECORDED run (btop/art.py's call)
            print("    " + c.guide_static)
            runs = [(os.path.basename(lg), open(lg, "rb").read()) for lg in logs]
            for ln in B.guide_run_checks(c, runs):
                print("    " + ln)
            for nm, demo in runs:
                print("    %s: %s" % (nm, B.visibility(c, demo=demo)[0][0]))
        if "--png" in sys.argv:
            out = sys.argv[sys.argv.index("--png") + 1]
            os.makedirs(out, exist_ok=True)
            boxes = []
            for ((wx, wy, z), w, h, dy) in BOXES:
                cx, cy = 16 * (wx - wy) + c.x0, 8 * (wx + wy) + 8 - 8 * z + c.y0 + dy
                boxes.append((int(cx - w // 2), int(cy - h // 2), w, h))
            print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=2))
            print(A.picture_png(c, out, pal=2))
