#!/usr/bin/env python3
"""ARCHWAY PARK's art (course 13, PARK; ART.md beside this file is the write-up).  Host only; nothing in `make` runs
it.  ../artkit.py is the kit; this file is the artwork's SOURCE, and the `.bba` files it writes
(apps/bonanza/courses/park_*.bba) are committed.  park.bbc is the owner's own layout, not a sketch.py's output, so
this file installs its art itself: one block at the END of the course under `# ART (park/ART.md)`, replaced whole
on every --install (the clock's and the song's lines are elsewhere in the file and are left alone).

    python3 docs/plans/bonanza-courses/park/art.py [CONCEPT]            write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/park/art.py CONCEPT --install    ...and put them in park.bbc
    python3 docs/plans/bonanza-courses/park/art.py --price              each concept against none (four compiles)
    python3 docs/plans/bonanza-courses/park/art.py --png OUT            OUT/art-pieces.png (every concept, CGA over
                                                                        Hercules) and the course with the installed
                                                                        art, OUT/picture-cga.png and picture-herc.png

The brief (the owner, 2026-12-07): "art options (this is NOT a tutorial course, we don't need to point things out
in it)".  So nothing here explains a mechanic: no arrow, no sign, no word.  The art makes the stone arches stand in
a PARK - lawns, flowerbeds, paving - and every piece is floor PAINT (SPEC.md 142.23.2): no mask, no record, a block
of picture for each 8 x 8 it changes.

THE LEVER: a motif is ONE .bba placed on many tiles.  Every flat tile of one height sits on the same 8 x 8 phase
(16 (x - y) is a multiple of 8, and so is 8 (x + y)), and the checker gives a tile's neighbourhood two looks, so a
motif repeated over the inside of a lawn paints the SAME blocks again and again - the picture's block table keeps
one of each.  A tile is used only where the bare picture shows its top whole and in one ink (`clean`): nothing
stands in front of it, no prop, clock or arch is drawn on it.

Inks are the course's (`palette 0`): 0 black, 1 GREEN, 2 RED, 3 YELLOW; on the Hercules 1 and 2 are one grey
checker and 3 is white, so every form is carried by 3 and black too.  Every line is in the WORLD form (SPEC.md
142.58.89): a cell's corner (a, b) at height z at (16 (a - b), 8 (a + b) - 8 z)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402

PAL = 0
COURSE = os.path.join(A.COURSES, "park.bbc")
MARK = "# ART (park/ART.md)"
G, R, Y = 1, 2, 3                                      # palette 0's inks
K = 0

# the places the play needs (park.bbc): --check refuses a motif on one even when the picture shows it bare
KEEP_CLEAR = {(23, 39),                                                 # the start
              (23, 37), (33, 26), (14, 21), (5, 3),                     # the clocks (a clock agent may move them)
              (26, 29), (40, 24), (10, 33), (9, 15), (14, 25), (20, 15),  # the checkpoints
              (35, 37), (36, 37), (37, 37), (38, 37), (39, 37),         # the cracks
              (9, 24), (10, 24), (20, 13), (29, 33), (28, 33)}          # the boosts, the platform, the tube


# ---- the bare course ------------------------------------------------------------------------------------------------
def bare_text():
    """park.bbc without the ART block"""
    text = open(COURSE).read()
    i = text.find(MARK)
    return text if i < 0 else text[:i].rstrip("\n") + "\n"


def flats(text):
    """{cell: z} of every whole flat FLOOR the text lays (the last statement for a cell wins; a wall, a half tile, an
    arch, a ramp or a float on a cell drops it)"""
    cells = {}
    for ln in text.split("\n"):
        m = re.match(r"(floor|wall|float|archway|goal)( half \w+)? (rect|tile) (\d+) (\d+)(?: (\d+) (\d+))? ?(.*)",
                     ln)
        if not m:
            continue
        kind, half, shape = m.group(1), m.group(2), m.group(3)
        a, b = int(m.group(4)), int(m.group(5))
        cs = ([(x, y) for x in range(a, int(m.group(6))) for y in range(b, int(m.group(7)))] if shape == "rect"
              else [(a, b)])
        rest = m.group(8)
        fl = re.match(r"flat ([\d.]+)$", rest)
        for cl in cs:
            if kind == "floor" and not half and fl:
                cells[cl] = float(fl.group(1))
            else:
                cells.pop(cl, None)
    return cells


def clean(c, cells):
    """the cells whose top the bare picture shows whole, in one ink, and not KEEP_CLEAR: {cell: (z, ink)}"""
    out = {}
    for (wx, wy), z in cells.items():
        if (wx, wy) in KEEP_CLEAR:
            continue
        cx, cy = 16 * (wx - wy) + c.x0, int(round(8 * (wx + wy) + 8 - 8 * z)) + c.y0
        inks = set()
        for y in range(cy - 7, cy + 7):
            for x in range(cx - 15, cx + 15):
                if abs(x + 0.5 - cx) / 16.0 + abs(y + 0.5 - cy) / 8.0 <= 0.86:
                    inks.add(c.pic[y][x] if 0 <= y < c.lines and 0 <= x < c.width else -1)
        if len(inks) == 1 and inks <= {G, Y}:
            out[(wx, wy)] = (z, inks.pop())
    return out


# ---- the motifs: one tile's paint, drawn round its top centre (0, 0) ------------------------------------------------
def _pat(px, rows, x, y):
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch != ".":
                px[(x + i, y + j)] = {"K": K, "G": G, "R": R, "Y": Y}[ch]


TUFT = ("K.K",
        ".K.")                                         # a flower's tuft of leaves


# grass: short blades, leaning either way, scattered - a texture, never a shape (a fan of blades read as an ARROW,
# and this course says nothing with arrows)
# Every blade lies inside the tile's MIDDLE TWO BLOCKS (x -8 - 7, y -4 - 3 from the top centre: a tile's centre is
# on a block row's middle and a block column's edge), so a painted tile changes two blocks that hold nothing of its
# neighbours, and every lawn tile of one height paints the same two: the price of a lawn is a few blocks, not a few
# a tile.  (MEASURED: blades over the whole top cost 49 blocks for 45 tiles; see ART.md.)
BLADES = ((-7, 1, 1, K), (-5, -2, -1, Y), (-2, 3, 1, K), (0, -2, 1, K), (2, 1, -1, Y), (5, -1, -1, K),
          (7, 2, -1, K), (-3, 0, -1, Y))         # (x, y of the root, lean, ink): dark blades and sunlit ones


def grass():
    """LAWN: eight blades of grass over a green tile, each two pixels on a slant"""
    px = {}
    for (x, y, lean, ink) in BLADES:
        px[(x, y)] = ink
        px[(x + lean, y - 1)] = ink
    assert all(-8 <= x < 8 and -4 <= y < 4 for (x, y) in px)
    return px


DAISY = (".YYY.",
         "YYRYY",
         ".YYY.",
         "..K..")                                      # yellow petals, a red eye, its stem
POPPY = (".RRR.",
         "RRYRR",
         ".RRR.",
         "..K..")                                      # red petals, a yellow eye (white petals' edge on the
#                                                       Hercules: the eye carries it)


def flowers():
    """FLOWERBED: two daisies, two poppies and a tuft of leaves on a green tile"""
    px = {}
    for (pat, x, y) in ((DAISY, -7, -3), (POPPY, -2, -4), (DAISY, 3, -3), (POPPY, -3, 0), (TUFT, 3, 2)):
        _pat(px, pat, x, y)                       # top-left corners: all inside the middle two blocks, as the grass
    assert all(-8 <= x < 8 and -4 <= y < 4 for (x, y) in px)
    return px


def _floor(fn):
    """paint fn(u, v) over a tile's top (artkit's Sheet.floor, at the origin)"""
    s = A.Sheet(0, 0)
    s.floor(0, 0, 0, fn, margin=0.06)
    cx, cy = s.tile(0, 0, 0)
    return {(x - cx, y - cy): ink for (x, y), ink in s.pix.items()}


def _flags(u, v):
    """PAVING: a yellow tile laid as four flagstones, the joints red (staggered, as a mason lays them)"""
    if abs(u - 0.5) < 0.03 and v < 0.52:
        return R
    if abs(v - 0.5) < 0.05:
        return R
    if abs(u - 0.3) < 0.03 and v > 0.48:
        return R
    return None


def paving():
    return _floor(_flags)


def _rosette(u, v):
    """MOSAIC: a round medallion of red and yellow tesserae set in black, eight petals round a red eye"""
    import math
    du, dv = u - 0.5, v - 0.5
    d = math.sqrt(du * du + dv * dv)
    if d > 0.44:
        return None
    if d > 0.39:
        return K
    if d < 0.09:
        return R
    if d < 0.13:
        return K
    a = (math.atan2(dv, du) / (2 * math.pi) * 8.0) % 1.0
    if d < 0.34 and abs(a - 0.5) < 0.5 * (0.34 - d) / 0.21 + 0.06:
        return R if d < 0.24 else Y
    return Y if (int(a * 2) & 1) else G


def mosaic():
    return _floor(_rosette)


MOTIFS = {"grass": grass, "flowers": flowers, "paving": paving, "mosaic": mosaic}


# ---- the concepts: which motif on which tiles -------------------------------------------------------------------------
# The LAWNS each concept dresses, as (x0, y0, x1, y1) inclusive - the flat open floors a ball crosses:
LAWNS = {"plaza": (24, 38, 33, 40),          # the start's plaza, at the arches' feet (z 4)
         "landing": (9, 32, 13, 34),         # the west landing, under the see-saw's arch (z 4)
         "terrace": (25, 28, 33, 29),        # the terrace above the tube (z 7)
         "walk": (25, 35, 31, 38),           # the low walk to the cracks (z 9)
         "lawn": (12, 24, 15, 26),           # the high lawn after the see-saw (z 11)
         "court": (18, 11, 21, 16),          # the colonnade's courts (ARWAY, z 1 and 5)
         "garden": (3, 3, 6, 7),             # the second goal's garden (ARWAY, z 1)
         "finish": (18, 36, 21, 38),         # round the first goal (z 3)
         "steps": (14, 37, 15, 38),          # the landing above the finish's ramp (z 6)
         "passage": (16, 32, 21, 34),        # the passage from the west landing to the walk (z 4)
         "isle": (12, 14, 13, 16),           # the isle at the first chute's head (z 4)
         "rise": (9, 14, 10, 19)}            # the rise past the see-saw's top (z 9)

# flowerbeds in a lawn: the cells (green ones; a yellow one is skipped) a FLOWERS motif takes instead of GRASS
BEDS = {(26, 40), (28, 40), (30, 40), (32, 40),                     # the plaza's front border, along its edge
        (9, 33),                                                    # the landing's corner
        (13, 24), (15, 26),                                         # the high lawn's two corners
        (25, 35), (30, 38),                                         # the walk's ends
        (25, 28), (33, 28),                                         # the terrace's ends
        (21, 15), (18, 14), (19, 11),                               # the courts
        (3, 3), (3, 5), (6, 4), (6, 6),                             # round the second goal
        (18, 37), (19, 36)}                                         # beside the first

# the mosaic medallions: the middle of each open floor (yellow or green alike)
MEDALLIONS = [(28, 39), (13, 25), (20, 12), (31, 28)]


def in_lawns(cell, names=None):
    for n, (a, b, c_, d) in LAWNS.items():
        if (names is None or n in names) and a <= cell[0] <= c_ and b <= cell[1] <= d:
            return True
    return False


def plan(concept, ok):
    """[(motif, cell, z)] for CONCEPT over the clean cells OK ({cell: (z, ink)})"""
    out = []
    for cell in sorted(ok):
        z, ink = ok[cell]
        if not in_lawns(cell):
            continue
        if concept == "lawns":                  # A: grass on every green tile, flowerbeds at the corners and borders
            if ink == G:
                out.append(("flowers" if cell in BEDS else "grass", cell, z))
        elif concept == "garden":               # B: A, and every yellow tile laid as paving
            if ink == G:
                out.append(("flowers" if cell in BEDS else "grass", cell, z))
            else:
                out.append(("paving", cell, z))
        elif concept == "mosaic":               # C: one medallion in the middle of each floor, the rest bare
            if cell in MEDALLIONS:
                out.append(("mosaic", cell, z))
    return out


CONCEPTS = ("lawns", "garden", "mosaic")
INSTALLED = "lawns"


# ---- the files and the lines ------------------------------------------------------------------------------------------
def write_bba(name):
    px = MOTIFS[name]()
    xs, ys = [x for x, _y in px], [y for _x, y in px]
    bx, by = min(xs), min(ys)
    w, h = max(xs) - bx + 1, max(ys) - by + 1
    rows = ["".join(str(px[(bx + i, by + j)]) if (bx + i, by + j) in px else "." for i in range(w))
            for j in range(h)]
    doc = {"grass": "a LAWN tile: eight blades of grass, dark and sunlit",
           "flowers": "a FLOWERBED tile: two daisies, two poppies and a tuft of leaves",
           "paving": "a PAVED tile: four flagstones, red joints",
           "mosaic": "a MOSAIC medallion: eight petals round a red eye"}[name]
    with open(os.path.join(A.COURSES, "park_%s.bba" % name), "w") as f:
        f.write("# ARCHWAY PARK: %s (park/art.py; one tile's paint, placed on many)\n" % doc + "\n".join(rows) + "\n")
    return bx, by


def lines(concept, ok):
    offs = {}
    out = []
    for motif, (wx, wy), z in plan(concept, ok):
        if motif not in offs:
            offs[motif] = write_bba(motif)
        bx, by = offs[motif]
        x, y = 16 * (wx - wy) + bx, int(round(8 * (wx + wy) + 8 - 8 * z)) + by
        out.append("art park_%s.bba %d %d world" % (motif, x, y))
    return out


def install(arts, concept):
    text = bare_text()
    block = [MARK, "# %s: %d tiles of floor paint, %d motifs (docs/plans/bonanza-courses/park/art.py %s --install)" % (
        concept, len(arts), len({a.split()[1] for a in arts}), concept)] + arts
    with open(COURSE, "w") as f:
        f.write(text + "\n".join(block) + "\n")


# ---- measuring ------------------------------------------------------------------------------------------------------
def _B():
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    os.environ["BB_CACHE"] = "0"                 # the compile cache keys no .bba file
    import bbcourse as B
    return B


def sizes(B, c):
    sh = c.sstored or [c.stored]
    return {"part": len(c.cga), "ident8": B.one_part_len(c.model, 8), "blocks": len(c.blocks),
            "masks": len(c.masks), "records": len(c.records),
            "lz4": sum(B.packed_len(x, "lz4") for x in sh)}


def compile_(B, text):
    return B.compile_course(text, fname=COURSE)


def bare():
    B = _B()
    text = bare_text()
    c = compile_(B, text)
    return B, text, c, clean(c, flats(text))


def price():
    B, text, c, ok = bare()
    base = sizes(B, c)
    rows = [("none", base, 0)]
    for k in CONCEPTS:
        arts = lines(k, ok)
        rows.append((k, sizes(B, compile_(B, text + "\n".join(arts) + "\n")), len(arts)))
    for label, z, n in rows:
        print("%-8s %3d tiles  blocks %4d (%+d)  part %6d (%+d)  ident8 %6d (%+d)  masks %3d (%+d)  records %4d (%+d)"
              "  LZ4 %6d (%+d)" % (label, n, z["blocks"], z["blocks"] - base["blocks"], z["part"],
                                   z["part"] - base["part"], z["ident8"], z["ident8"] - base["ident8"], z["masks"],
                                   z["masks"] - base["masks"], z["records"], z["records"] - base["records"], z["lz4"],
                                   z["lz4"] - base["lz4"]), flush=True)


# crops: (caption, cell, z, w, h) - the plaza, the landing and the high lawn
BOXES = (("the start's plaza", (29, 38), 4, 200, 96), ("the west landing", (11, 33), 4, 128, 80),
         ("the high lawn", (13, 25), 11, 128, 72))


def png(out):
    """art-pieces.png: for each crop, the bare course and each concept (CGA over Hercules); and the installed art's
    whole picture"""
    from PIL import Image
    B, text, c, ok = bare()
    variants = [("none", c)] + [(k, compile_(B, text + "\n".join(lines(k, ok)) + "\n")) for k in CONCEPTS]
    sheets = []
    for k, cc in variants:
        boxes = []
        for (_cap, (wx, wy), z, w, h) in BOXES:
            cx, cy = 16 * (wx - wy) + cc.x0, 8 * (wx + wy) - int(8 * z) + cc.y0
            boxes.append((int(cx - w // 2), int(cy - h // 2), w, h))
        p = os.path.join(out, "art-%s.png" % k)
        A.crop_png(cc, boxes, p, pal=PAL, zoom=2)
        sheets.append(Image.open(p))
    W_ = max(s.size[0] for s in sheets)
    img = Image.new("RGB", (W_, sum(s.size[1] + 10 for s in sheets)), (40, 40, 40))
    y = 0
    for s in sheets:
        img.paste(s, (0, y))
        y += s.size[1] + 10
    img.save(os.path.join(out, "art-pieces.png"))
    for k, _c in variants:
        os.remove(os.path.join(out, "art-%s.png" % k))
    print(os.path.join(out, "art-pieces.png"))
    inst = dict(variants)[INSTALLED]
    print(A.picture_png(inst, out, pal=PAL))


if __name__ == "__main__":
    args = sys.argv[1:]
    concept = next((a for a in args if a in CONCEPTS), INSTALLED)
    if "--price" in args:
        price()
    elif "--png" in args:
        png(args[args.index("--png") + 1])
    else:
        B, text, c, ok = bare()
        arts = lines(concept, ok)
        for ln in arts:
            print(ln)
        if "--install" in args:
            install(arts, concept)
            print("art.py: %d lines installed in %s" % (len(arts), COURSE))
