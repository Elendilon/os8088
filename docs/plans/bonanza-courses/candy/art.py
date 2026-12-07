#!/usr/bin/env python3
"""SUGAR RUSH's art (CANDY; ART.md is the write-up, CLOCKS.md the clocks): a handful of pieces of PAINT, each a
file of its own (apps/bonanza/courses/candy_*.bba) and a line of its own in candy.bbc, which candy/sketch.py
writes from lines() here - so a re-emitted course keeps its art and any piece is struck by deleting it from
PIECES.  The course has no gate.  Host only; nothing in `make` runs it.  ../artkit.py is the kit; this file is the
artwork's SOURCE and the `.bba` files it writes are committed:

    python3 docs/plans/bonanza-courses/candy/art.py            write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/candy/art.py --check    ...and compile the course: every line is in it as
                                                               printed, no piece covers a place the play needs
    python3 docs/plans/bonanza-courses/candy/art.py --png OUT  ...and OUT/picture-cga.png, picture-herc.png and
                                                               OUT/art-pieces.png (each piece in place, both cards)
    BB_CACHE=0 python3 .../candy/art.py --price DIR [ROWS]     what each piece costs: the course with no art, with
                                                               each piece alone, and with all (scratch in DIR)
    python3 .../candy/art.py --check --log DIR/BZDCANDY.BIN --log DIR/BZDCANDY-LACE.BIN   ...and the guide's run
                                                               checks and the visibility audit on each recorded run

Take every number with BB_CACHE=0: the tool's compile cache does not notice a changed .bba file.

Every line is in the WORLD form (SPEC.md 142.58.89): pixels of the course's own projection, a cell's centre (wx,
wy) on a floor z units up at (16 (wx - wy), 8 (wx + wy) + 8 - 8 z).  The picture's x0 is 416 and y0 92, so a
block boundary falls on a projection x that is a multiple of 8 and a projection y that is 4 more than one.

`palette 1 ground 1`, by index: 0 is the void's dark BLUE on the CGA (every edge, and "black" paint), 1 cyan, 2
magenta (the shop's pink), 3 white.  On the Hercules 0 is black, 1 and 2 one grey checker, 3 white - so every form
is carried by white and blue as well (artkit's rule).  Paint has no depth over the void (SPEC.md 142.23.2); on a
floor top or a face it takes that surface's depth, so every piece here lies on a top or a face.

THE ROOM (CANDY.md section 9): the binding size, the 8-byte identity form plus the song, was 60,979 of 65,024
before the art; 2,500 stay free for the owner, and the clock the study picked (the gumball machine, CLOCKS.md)
will cost its own when the tool has it.  The pieces are drawn to REPEAT with the floor's own checker (a pattern
fixed to the tile, the same on every tile of a colour), because a picture block that repeats is stored once: a
piece's price is the blocks it makes UNIQUE, not the tiles it covers."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

A.PALS[1] = ((0, 0, 170), (85, 255, 255), (255, 85, 255), (255, 255, 255))   # palette 1, ground 1 (blue)

# (sketch.py's) heights: the spring bed and the lace 9, the landing and the counter 8, the forest 7, the cake's
# tiers 3, 5, 7 over the icing at 1
ZB, ZL, ZF = 9, 8, 7
TIERS = ((44, 42, 54, 52, 3), (44, 42, 52, 50, 5), (44, 42, 50, 48, 7))    # x0, y0, x1, y1 (exclusive), z

# the places the art must leave alone (candy.bbc): every prop's tile, each clock's, the start, the flags, the cup
# and the candles - so --check can say no piece is ON one
KEEP_CLEAR = ([((9, 6), 16), ((11, 7), 16), ((11, 9), 13), ((8, 8), 16), ((29, 41), 7), ((54, 48), 4),
               ((34, 31), ZL), ((35, 44), ZF), ((42, 55), 4), ((46, 44), 7)]
              + [((x, y), ZB) for x in (19, 20) for y in (16, 17)]
              + [((x, y), 1) for x in (54, 55) for y in (52, 53)] + [((x, y), 3) for x in (52, 53) for y in (50, 51)]
              + [((x, y), 5) for x in (50, 51) for y in (48, 49)]
              + [((x, y), ZL) for cx, cy in ((32, 35), (35, 36), (32, 38)) for x in (cx - 1, cx) for y in (cy - 1, cy)]
              + [((x, y), ZF) for x, y in ((31, 41), (33, 43), (35, 41), (31, 44), (36, 43), (36, 44))]
              + [((x, y), 7) for x in (45, 46, 47) for y in (43, 44, 45)])


def sheet():
    return A.Sheet(0, 0)


def flip(fn):
    """a floor paint turned half round (u and v mirrored): up the screen becomes down it"""
    return lambda u, v: fn(1.0 - u, 1.0 - v)


# ---- 1. the SPRING BED's arrow: steer onto the springs, then hold DOWN (CANDY.md 3, the one skill ask) -------
def bed():
    """two arrows DOWN THE SCREEN on the bed's diagonal into its spring block (19..20, 16..17): the tiles the
    spiral's ball crosses on its way in, pointing at the springs and saying the key at once"""
    s = sheet()
    for (wx, wy) in ((17, 14), (18, 15)):
        s.floor(wx, wy, ZB, flip(A.up_arrow))
    return s


# ---- 2. the LIQUORICE LACE: a red twisted lace down the band's middle lane, bed to landing ------------------
def lace():
    """the lace (sketch.py: rows 18 - 32, cells y - 4 .. y - 2) runs straight down the screen, so its middle lane
    is one screen column (projection x -48): a red liquorice twist, blue-edged, a white glint on each turn, the
    stripes repeating every 8 lines - with the floor's period of 16 the blocks it makes repeat down the band"""
    s = sheet()
    xs = range(-51, -45)                               # six pixels, -48 the lane's centre
    cells = [(y - 3, y) for y in range(18, 33)]        # the middle lane's cells, top to bottom
    _cx, ytop = s.tile(cells[0][0], cells[0][1], ZB)
    _cx, ybot = s.tile(cells[-1][0], cells[-1][1], ZB)
    for y in range(ytop - 2, ybot + 3):
        for x in xs:
            d = x + 48
            if x in (xs[0], xs[-1]):
                ink = K
            else:
                t = (y - 2 * d) % 8
                ink = W if t == 0 else (K if t in (5, 6) else M)
            s.put(x, y, ink)
    return s


# ---- 3. HUNDREDS AND THOUSANDS on the landing and the counter -----------------------------------------------
# the plain tiles only: not the sand, not a rail's side, not a gumdrop's 2 x 2 nor the cells behind one (a dome
# 11 px high stands over them), not the flag's cell nor the cells behind it
_HUMPS = ((32, 35), (35, 36), (32, 38))
_SPR = [(-10, -1, M, 0), (-4, -4, K, 1), (2, -3, W, 0), (6, 0, M, 1), (-3, 1, C, 0), (3, 3, K, 0),
        (-9, 1, C, 1), (7, -2, K, 0), (-7, 3, W, 1), (0, 5, M, 0), (-2, -5, M, 1), (7, 2, W, 1)]
#   (dx, dy, ink, slant) off a tile's centre: a 3-px dash, level or slanted up the tile's grain


def _sprinkle_cells():
    out = [(34, 28), (31, 31), (31, 32), (32, 32), (33, 32), (34, 32)]     # the landing (31..35, 28..32)
    bad = set()
    for cx, cy in _HUMPS:
        bad |= {(x, y) for x in range(cx - 2, cx + 1) for y in range(cy - 2, cy + 1)}
    for y in range(33, 39):                            # the counter (30..36, 33..38)
        for x in range(30, 37):
            if (x, y) not in bad:
                out.append((x, y))
    return out


def sprinkles():
    s = sheet()
    for (wx, wy) in _sprinkle_cells():
        cx, cy = s.tile(wx, wy, ZL)
        for (dx, dy, ink, sl) in _SPR:
            for k in range(3):
                s.put(cx + dx + k, cy + dy - (sl and k == 2), ink)
    return s


# ---- 4. ICING DRIPS down the cake's tiers ---------------------------------------------------------------------
# a white band of icing under each tier's front edge with a drip every 8 px, on both front faces (+x, the right
# face; +y, the left), the pattern fixed to the cell so it repeats along the face.  Not on tier 1's right face
# beside the cake's clock (54, 48), nor under a spring block's corner cells
_DRIP = (1, 1, 2, 4, 5, 4, 2, 1)                       # the icing's depth under the edge, px, across 8 columns


_SPRINGS = {(x, y) for (x0, y0) in ((52, 50), (50, 48)) for x in (x0, x0 + 1) for y in (y0, y0 + 1)}


def drips():
    s = sheet()
    for (x0, y0, x1, y1, z) in TIERS:
        for wy in range(y0, y1):                       # the RIGHT face (+x): under the edge from the bottom vertex
            if (z == 3 and 47 <= wy <= 49) or (x1 - 1, wy) in _SPRINGS:     # (the clock stands there; a spring
                continue                                                  # block's own corner is left plain)
            cx, cy = s.tile(x1 - 1, wy, z)
            for i in range(16):
                X = cx + i
                ye = cy + 8 - (i + 1) // 2
                for k in range(1, 1 + _DRIP[i % 8]):
                    s.put(X, ye + k, W)
                s.put(X, ye + 1 + _DRIP[i % 8], K if _DRIP[i % 8] > 2 else M)
        for wx in range(x0, x1):                       # the LEFT face (+y): under the edge to the bottom vertex
            if (wx, y1 - 1) in _SPRINGS:
                continue
            cx, cy = s.tile(wx, y1 - 1, z)
            for i in range(16):
                X = cx - 16 + i
                ye = cy + i // 2
                for k in range(1, 1 + _DRIP[i % 8]):
                    s.put(X, ye + k, W)
                s.put(X, ye + 1 + _DRIP[i % 8], K if _DRIP[i % 8] > 2 else M)
    return s


# ---- 5. the JELLIES' shine: a white glint on every jelly tile ---------------------------------------------------
JELLIES = ((22, 19, 11), (25, 22, 10), (28, 25, 9))   # (sketch.py) each 4 x 4: its NW cell and its height
_GLINT = ((-7, -1), (-6, -2), (-5, -2), (-4, -3), (-3, -3), (-2, -3), (-8, 0), (1, -4))


def jelly():
    """the tool draws a bounce floor in its own hatch; a curved glint at each tile's upper left, the same on every
    tile, makes the three trampolines read as jelly (white: it is carried on the Hercules as well)"""
    s = sheet()
    for (x0, y0, z) in JELLIES:
        for wx in range(x0, x0 + 4):
            for wy in range(y0, y0 + 4):
                cx, cy = s.tile(wx, wy, z)
                for (dx, dy) in _GLINT:
                    s.put(cx + dx, cy + dy, W)
    return s


# ---- the pieces -> their files and `art` lines ------------------------------------------------------------------
PIECES = (("candy_bed", bed, None, "SUGAR RUSH: the spring bed's arrows, down the screen into the springs - hold DOWN "
                                    "(candy/art.py)"),
          ("candy_lace", lace, None, "SUGAR RUSH: the liquorice lace, a red twist down the slow way's middle lane "
                                     "(candy/art.py)"),
          ("candy_sprinkles", sprinkles, None, "SUGAR RUSH: hundreds and thousands on the landing and the counter "
                                               "(candy/art.py)"),
          ("candy_drips", drips, None, "SUGAR RUSH: icing drips down the cake's tiers (candy/art.py)"),
          ("candy_jelly", jelly, None, "SUGAR RUSH: a glint on every jelly tile (candy/art.py)"))
STRUCK = ()


def pieces():
    return [(name, fn(), on, comment) for name, fn, on, comment in PIECES]


def lines():
    out = []
    for name, s, on, comment in pieces():
        ln = s.write(name, comment) + " world"
        out.append(ln + (" on %d %d" % on if on else ""))
    return out


def tile_px(wx, wy, z):
    """the projection pixels of a tile's top diamond, its border included"""
    cx, cy = 16 * (wx - wy), int(round(8 * (wx + wy) + 8 - 8 * z))
    return {(x, y) for y in range(cy - 9, cy + 9) for x in range(cx - 17, cx + 17)
            if abs(x + 0.5 - cx) / 17.0 + abs(y + 0.5 - cy) / 9.0 <= 1.0}


def check(arts):
    """the course carries every line as printed, and no piece covers a place KEEP_CLEAR names"""
    text = open(os.path.join(A.COURSES, "candy.bbc")).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: candy.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _on, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(os.path.join(A.COURSES, "candy.bbc"))
    forms = {r: B.one_part_len(c.model, r) for r in (4, 8)}      # SPEC.md 142.30.4.1: both forms must fit one part
    sh = c.sstored or [c.stored]
    print("art.py: ONE part %d bytes in RAM (of 65,024; the play compile, no song); its 8-byte identity form %d "
          "(%d to spare before the song); %d blocks; %d occluder masks of 256, %d records; LZ4 %d (the 90 s class "
          "18,825)" % (len(c.cga), forms.get(8, 0), 65024 - forms.get(8, 0), len(c.blocks), len(c.masks),
                       len(c.records), sum(B.packed_len(x, "lz4") for x in sh)))
    return c


def price(out, only=None):
    """the course compiled with no art, with each piece alone and with every piece: blocks, masks, records, the
    part, its 8-byte identity form and LZ4 (the play compile, no song), two compiles at a time"""
    from multiprocessing import Pool
    text = open(os.path.join(A.COURSES, "candy.bbc")).read()
    names = [n for n, _f, _o, _c in PIECES]
    jobs = [("none", ())] + [(n, (n,)) for n in names] + [("all", tuple(names))]
    if only:                                           # (a shared machine: the rows asked for alone)
        jobs = [j for j in jobs if j[0] in only]
    os.makedirs(out, exist_ok=True)
    args = []
    for tag, keep in jobs:
        t = "\n".join(ln for ln in text.split("\n")
                      if not (ln.startswith("art candy_") and ln.split()[1][:-4] not in keep))
        path = os.path.join(out, "candy-%s.bbc" % tag)
        open(path, "w").write(t)
        args.append((tag, path))
    with Pool(2) as pool:
        rows = dict(pool.map(_price1, args))
    base = rows.get("none") or dict((k, 0) for k in next(iter(rows.values())))
    print("%-16s %7s %6s %8s %7s %7s %6s" % ("piece", "blocks", "masks", "records", "part", "ident8", "LZ4"))
    for tag, _k in jobs:
        r = rows[tag]
        print("%-16s %7s %6s %8s %7s %7s %6s" % ((tag,) + tuple(
            ("%d" % r[k]) if tag == "none" else ("%+d" % (r[k] - base[k])) for k in
            ("blocks", "masks", "records", "part", "ident8", "lz4"))))
    print("(the row 'none' is absolute; the others are against it)")


def _price1(a):
    tag, path = a
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(path)
    sh = c.sstored or [c.stored]
    return tag, {"blocks": len(c.blocks), "masks": len(c.masks), "records": len(c.records), "part": len(c.cga),
                 "ident8": B.one_part_len(c.model, 8), "lz4": sum(B.packed_len(x, "lz4") for x in sh)}


# the crops art-pieces.png shows: (a cell and its height, the crop's width and height in px)
BOXES = (((18, 15, 9), 96, 56), ((22, 25, 9), 72, 136), ((26, 23, 10), 120, 120), ((33, 33, 8), 160, 112),
         ((49, 47, 4), 280, 150))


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
        print("art.py: candy compiles at X0 %d, Y0 %d; every piece placed, none on the play's places" % (c.x0, c.y0))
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
            for ((wx, wy, z), w, h) in BOXES:
                cx, cy = 16 * (wx - wy) + c.x0, 8 * (wx + wy) + 8 - 8 * z + c.y0
                boxes.append((int(cx - w // 2), int(cy - h // 2), w, h))
            print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=1))
            print(A.picture_png(c, out, pal=1))
