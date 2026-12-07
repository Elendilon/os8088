#!/usr/bin/env python3
"""HOLLOW MANOR's art (MANOR; ART.md is the write-up, CLOCKS.md the clocks): a handful of pieces of PAINT, each a
file of its own (apps/bonanza/courses/manor_*.bba) and a line of its own in manor.bbc, which manor/sketch.py writes
from lines() here - so a re-emitted course keeps its art and any piece is struck by deleting it from PIECES.  The
three gates keep the tool's own `door` and `crumble` art (ART.md says why).  Host only; nothing in `make` runs it.
../artkit.py is the kit; this file is the artwork's SOURCE and the `.bba` files it writes are committed:

    python3 docs/plans/bonanza-courses/manor/art.py            write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/manor/art.py --check    ...and compile the course: every line is in it as
                                                               printed, no piece covers a place the play needs
    python3 docs/plans/bonanza-courses/manor/art.py --png OUT  ...and OUT/picture-cga.png, picture-herc.png and
                                                               OUT/art-pieces.png (each piece in place, both cards)
    BB_CACHE=0 python3 .../manor/art.py --price DIR [ROWS]     what each piece costs: the course with no art, with
                                                               each piece alone, and with all (scratch in DIR)
    python3 .../manor/art.py --check --log DIR/BZDMANOR.BIN --log DIR/BZDMANOR-CRYPT.BIN   ...and the guide's run
                                                               checks and the visibility audit on each recorded run

Take every number with BB_CACHE=0: the tool's compile cache does not notice a changed .bba file.

Every line is in the WORLD form (SPEC.md 142.58.89): pixels of the course's own projection, a cell's centre (wx,
wy) on a floor z units up at (16 (wx - wy), 8 (wx + wy) + 8 - 8 z).

`palette 1 dim`, by index: 0 black (every edge, and "black" paint), 1 dim cyan, 2 dim magenta, 3 light GREY - the
brightest ink the course has, its moonlight.  On the Hercules 0 is black, 1 and 2 one grey checker, 3 white - so
every form is carried by grey and black as well (artkit's rule).  Paint has no depth over the void (SPEC.md
142.23.2); on a floor top or a face it takes that surface's depth, so every piece here lies on a top or a face.

THE ROOM (MANOR.md section 9): the budget that binds first is LZ4, 3,368 under the 90 s class's 18,825 before the
art; the art and the clock spend at most about 2,300 of it and leave 1,000 for the owner.  The pieces are drawn to
REPEAT where they can (a pattern fixed to the tile, the same on every tile), because a picture block that repeats is
stored once: a piece's price is the blocks it makes UNIQUE, not the tiles it covers."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

A.PALS[1] = ((0, 0, 0), (0, 170, 170), (170, 0, 170), (170, 170, 170))     # palette 1 dim

ZG, ZH, ZC, ZU, ZR = 4, 5, 2.5, 9, 15                  # (sketch.py) the graveyard, hall, cellar, upper floor, ridge

# (sketch.py) the hall's lists
HATCH, RUG = (19, 24), [(18, 23), (18, 24), (18, 25), (19, 23), (19, 25)]
BUMP = [(18, 21), (17, 24)]
WALK = [(20, 20), (20, 21), (20, 22), (19, 22), (18, 22), (17, 22), (16, 22), (15, 22), (15, 23), (15, 24), (15, 25)]
STONES = [(29, 26), (27, 26), (30, 22), (27, 20)]


def _cracks():
    return [(x, y) for x in range(15, 21) for y in range(20, 26)
            if (x + y) % 2 == 0 and (x, y) not in RUG + BUMP + WALK + [HATCH, (20, 24)]]


# the places the art must leave alone (manor.bbc): every prop's tile, each clock's, the start, the flags and the goals
# - so --check can say no piece is ON one
KEEP_CLEAR = ([((x, y), ZH) for (x, y) in _cracks() + BUMP + [HATCH, (24, 21), (23, 20)]]
              + [((21, 24), ZC), ((24, 28), ZC), ((25, 28), ZG), ((27, 29), ZG)]                 # the tubes, the door
              + [((x, y), ZG) for x in (26, 27) for y in (31, 32)] + [((31, 24), ZG), ((28, 27), ZG)]
              + [((14, y), ZU - 1) for y in range(16, 20)] + [((14, y), ZU - 3) for y in range(21, 25)]   # the stair
              + [((x, y), ZU) for (x, y) in ((13, 14), (9, 33), (14, 15), (13, 15), (10, 30), (9, 31), (10, 31),
                                             (8, 31), (9, 22), (11, 16), (11, 18), (8, 24), (10, 27), (10, 28),
                                             (10, 29))]
              + [((x, y), ZR) for (x, y) in ((8, 23), (8, 14), (9, 18), (8, 12), (7, 11), (7, 12))]
              + [((21, 20), ZH)])


def sheet():
    return A.Sheet(0, 0)


def rface(s, wx, wy, z, h, fn):
    """paint on a block's RIGHT (+x) face under the top at z, h units of it: fn(i, d) -> ink or None, i 0 - 15
    across from the near corner, d 0 - 8h - 1 down from the top edge (its outline left alone)"""
    cx, cy = s.tile(wx, wy, z)
    for i in range(1, 15):
        e = cy + 8 - (i + 1) // 2
        for d in range(1, int(8 * h) - 1):
            ink = fn(i, d)
            if ink is not None:
                s.put(cx + i, e + d, ink)


def lface(s, wx, wy, z, h, fn):
    """the same on the LEFT (+y) face: i 0 - 15 across from the far (left) corner to the near one"""
    cx, cy = s.tile(wx, wy, z)
    for i in range(1, 15):
        e = cy + (i + 1) // 2
        for d in range(1, int(8 * h) - 1):
            ink = fn(i, d)
            if ink is not None:
                s.put(cx - 16 + i, e + d, ink)


# ---- 1. the WALK: the boards that hold, through the hall of trapdoors (MANOR.md 3: the answer to the cracks) -------
def boards(u, v):
    """grey boards along x with black seams, a joint staggered on each - the one floor in the hall that is sound"""
    if abs(v - 0.36) < 0.035 or abs(v - 0.66) < 0.035:
        return K
    if (abs(u - 0.5) < 0.03 and v < 0.36) or (abs(u - 0.25) < 0.03 and 0.36 < v < 0.66) or \
            (abs(u - 0.75) < 0.03 and v > 0.66):
        return K
    return W


def walk():
    s = sheet()
    for (wx, wy) in WALK:
        s.floor(wx, wy, ZH, boards)
    return s


# ---- 2. the RUG: a threadbare border round the open hatch (the secret: a rug laid over a trapdoor) ------------------
def rug():
    s = sheet()
    for (wx, wy) in RUG:
        def fn(u, v, wx=wx, wy=wy):
            X, Y = wx + u, wy + v                      # world, the rug 18 - 20 by 23 - 26
            d = min(X - 18, 20 - X, Y - 23, 26 - Y)
            if 0.12 <= d < 0.2:
                return W if (int(X * 8) + int(Y * 8)) % 3 else None    # worn through in places
            if d < 0.08 and (Y < 23.1 or Y > 25.9) and int(X * 12) % 2 == 0:
                return W                               # the fringe at its two ends
            return None
        s.floor(wx, wy, ZH, fn, margin=0.05)
    return s


# ---- 3. the GRAVES: a mound before each headstone and a cross on its face ----------------------------------------
_CROSS = ("..W..", "..W..", "WWWWW", "..W..", "..W..", "..W..")


def mound(u, v):
    e = ((u - 0.5) / 0.22) ** 2 + ((v - 0.5) / 0.44) ** 2
    if e > 1.0:
        return None
    if e > 0.62 and u + v < 0.85:
        return W                                       # the moonlit edge
    if e > 0.8:
        return K
    k = int(u * 32) + int(v * 32)
    if k % 7 == 0:
        return C                                       # moss
    return M if k % 3 == 0 else K                      # the earth, fresh turned


def graves():
    s = sheet()
    for (wx, wy) in STONES:
        s.floor(wx, wy + 1, ZG, mound)                 # the grave before its stone (+y, down the screen's left)
        cx, cy = s.tile(wx, wy, ZG + 1.25)
        s.pat(_CROSS, cx - 10, cy + 6)                 # the cross, on the stone's left face (the grave's side)
    return s


# ---- 4. FOOTPRINTS in the dust along the gallery's wall lane (MANOR.md 3: 216 of 256 cross there) -----------------
_PRINTS = ((0.36, 0.12), (0.62, 0.36), (0.36, 0.6), (0.62, 0.84))


def prints(u, v):
    for (pu, pv) in _PRINTS:
        if ((u - pu) / 0.07) ** 2 + ((v - pv) / 0.1) ** 2 <= 1.0:
            return K
    return None


def dust():
    s = sheet()
    for (wx, wy) in ((12, 15), (11, 17), (11, 19)):
        s.floor(wx, wy, ZU, prints)
    return s


# ---- 5. the BOOKS on the shelves: the bookcase that is a door (the library's and the study's faces) ---------------
_BOOKINK = (M, C, W, M, K, C, W, M, C)


def books(seed):
    def fn(i, d):
        shelf, r = divmod(d, 8)
        if r == 7 or i in (1, 14):
            return K                                   # the shelf boards and the case's sides
        k = (i + 3 * shelf + seed) // 2               # a book every 2 px
        tall = 2 + (k * 5 + shelf + seed) % 4         # how far below the shelf above its top is
        if r < tall - 1:
            return None if r < tall - 2 else K         # the gap over a short book
        if (i + 3 * shelf + seed) % 2 == 1 and (k + shelf) % 3 == 0:
            return K                                   # the spine's edge
        return _BOOKINK[(k + 2 * shelf + seed) % len(_BOOKINK)]
    return fn


def shelves():
    s = sheet()
    rface(s, 9, 20, ZU + 3, 3, books(0))               # the library's bookcase, two cells of it
    rface(s, 9, 21, ZU + 3, 3, books(5))
    lface(s, 9, 21, ZU + 3, 3, books(2))               # its end over the alcove (the door)
    rface(s, 8, 30, ZU + 3, 3, books(7))               # the same shelves in the study, from behind
    return s


# ---- 6. SLATES on the ridge ------------------------------------------------------------------------------------
def slates(u, v):
    """rows of slates across the ridge, each row's joints half a slate along from the last's"""
    row = int(v * 4)
    if v * 4 - row < 0.14:
        return K                                       # a course's lower edge
    seams = (1 / 3.0, 2 / 3.0) if row % 2 == 0 else (1 / 6.0, 0.5, 5 / 6.0)
    return K if any(abs(u - b) < 0.025 for b in seams) else None


def ridge():
    s = sheet()
    for wy in range(15, 23):
        s.floor(8, wy, ZR, slates)
    return s


# ---- 7. COAL on the heap the hatch drops the ball on --------------------------------------------------------------
_LUMPS = ((0.25, 0.3, 0.1), (0.6, 0.22, 0.12), (0.45, 0.62, 0.13), (0.78, 0.7, 0.09), (0.2, 0.78, 0.08))


def coal(u, v):
    for (lu, lv, r) in _LUMPS:
        e = ((u - lu) / r) ** 2 + ((v - lv) / (r * 1.3)) ** 2
        if e <= 1.0:
            return W if (e > 0.45 and u < lu and v < lv) else K
    return None


def cellar():
    s = sheet()
    for (wx, wy) in ((21, 23), (22, 23), (22, 24), (21, 25), (22, 25)):
        s.floor(wx, wy, ZC, coal)
    return s


# ---- 8. a SKULL in the crypt, by the hidden goal ----------------------------------------------------------------
_SKULL = ("..KKKKK..",
          ".KWWWWWK.",
          "KWWWWWWWK",
          "KWKKWKKWK",
          "KWKKWKKWK",
          "KWWWKWWWK",
          ".KWWWWWK.",
          "..KWKWK..",
          "...KKK...")
_BONE = ("KK.....KK", "WWKKKKKWW", "KK.....KK")


def crypt():
    s = sheet()
    cx, cy = s.tile(28, 31, ZG)
    s.pat(_SKULL, cx - 4, cy - 7)
    cx, cy = s.tile(28, 30, ZG)
    s.pat(_BONE, cx - 4, cy - 1)
    return s


# ---- the pieces -> their files and `art` lines ------------------------------------------------------------------
PIECES = (("manor_walk", walk, "HOLLOW MANOR: the walk's sound boards through the hall of trapdoors (manor/art.py)"),
          ("manor_rug", rug, "HOLLOW MANOR: a threadbare rug's border round the open hatch (manor/art.py)"),
          ("manor_graves", graves, "HOLLOW MANOR: a grave before each headstone, a cross on its face (manor/art.py)"),
          ("manor_dust", dust, "HOLLOW MANOR: footprints in the dust along the gallery's wall lane (manor/art.py)"),
          ("manor_books", shelves, "HOLLOW MANOR: books on the shelves - the bookcase that is a door (manor/art.py)"),
          ("manor_slates", ridge, "HOLLOW MANOR: slates on the ridge (manor/art.py)"),
          ("manor_coal", cellar, "HOLLOW MANOR: coal on the cellar's heap (manor/art.py)"),
          ("manor_skull", crypt, "HOLLOW MANOR: a skull and a bone in the crypt (manor/art.py)"))
STRUCK = ("manor_rug",)               # (drawn and priced: +51 LZ4, and it barely shows on either card - ART.md)


def pieces():
    return [(name, fn(), comment) for name, fn, comment in PIECES if name not in STRUCK]


def lines():
    return [s.write(name, comment) + " world" for name, s, comment in pieces()]


def tile_px(wx, wy, z):
    """the projection pixels of a tile's top diamond, its border included"""
    cx, cy = 16 * (wx - wy), int(round(8 * (wx + wy) + 8 - 8 * z))
    return {(x, y) for y in range(cy - 9, cy + 9) for x in range(cx - 17, cx + 17)
            if abs(x + 0.5 - cx) / 17.0 + abs(y + 0.5 - cy) / 9.0 <= 1.0}


def check(arts):
    """the course carries every line as printed, and no piece covers a place KEEP_CLEAR names"""
    text = open(os.path.join(A.COURSES, "manor.bbc")).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: manor.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(os.path.join(A.COURSES, "manor.bbc"))
    song = len(B._music()[1][B.course_song(c)])
    f8 = B.one_part_len(B._nosong(c.model), 8)
    print("art.py: ONE part %d bytes in RAM (this compile, no song; of 65,024); THE FORM THAT BINDS, its 8-byte identity form "
          "%d plus the song's %d: %d (%d to spare); %d blocks; %d occluder masks of 256, %d records; LZ4 %d without "
          "the song (`--sizes` adds it)" % (
              len(c.cga), f8, song, f8 + song, 65024 - f8 - song, len(c.blocks), len(c.masks), len(c.records),
              sum(B.packed_len(x, "lz4") for x in (c.sstored or [c.stored]))))
    return c


def price(out, only=None):
    """the course compiled with no art, with each piece alone and with every piece: blocks, masks, records, the
    part, its 8-byte identity form and LZ4 (the play compile, no song), two compiles at a time"""
    from multiprocessing import Pool
    text = open(os.path.join(A.COURSES, "manor.bbc")).read()
    names = [n for n, _f, _c in PIECES if n not in STRUCK]
    jobs = [("none", ())] + [(n, (n,)) for n in names] + [("all", tuple(names))]
    if only:                                           # (a shared machine: the rows asked for alone)
        jobs = [j for j in jobs if j[0] in only]
    os.makedirs(out, exist_ok=True)
    args = []
    for tag, keep in jobs:
        t = "\n".join(ln for ln in text.split("\n")
                      if not (ln.startswith("art manor_") and ln.split()[1][:-4] not in keep))
        path = os.path.join(out, "manor-%s.bbc" % tag)
        open(path, "w").write(t)
        args.append((tag, path))
    with Pool(2) as pool:
        rows = dict(pool.map(_price1, args))
    base = rows.get("none") or dict((k, 0) for k in next(iter(rows.values())))
    print("%-14s %7s %6s %8s %7s %7s %6s" % ("piece", "blocks", "masks", "records", "part", "ident8", "LZ4"))
    for tag, _k in jobs:
        r = rows[tag]
        print("%-14s %7s %6s %8s %7s %7s %6s" % ((tag,) + tuple(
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
BOXES = (((17, 22, ZH), 176, 120), ((28, 23, ZG), 150, 110), ((10, 19, ZU + 1), 120, 130), ((8, 19, ZR), 120, 120),
         ((22, 25, ZC), 100, 80), ((27, 30, ZG), 90, 80))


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
        print("art.py: manor compiles at X0 %d, Y0 %d; every piece placed, none on the play's places" % (c.x0, c.y0))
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
