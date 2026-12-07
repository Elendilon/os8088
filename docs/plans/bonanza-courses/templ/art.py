#!/usr/bin/env python3
"""THE SUNKEN TEMPLE's art (TEMPL; ART.md is the write-up, CLOCKS.md the clocks): a handful of pieces of PAINT, each
a file of its own (apps/bonanza/courses/templ_*.bba) and a line of its own in templ.bbc, which templ/sketch.py writes
from lines() here - so a re-emitted course keeps its art and any piece is struck by adding it to STRUCK.  Host only;
nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE and the `.bba` files it writes
are committed:

    python3 docs/plans/bonanza-courses/templ/art.py            write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/templ/art.py --check    ...and compile the course: every line is in it as
                                                               printed, no piece covers a place the play needs
    python3 docs/plans/bonanza-courses/templ/art.py --png OUT  ...and OUT/picture-cga.png, picture-herc.png and
                                                               OUT/art-pieces.png (each piece in place, both cards)
    BB_CACHE=0 python3 .../templ/art.py --price DIR [ROWS]     what each piece costs: the course with no art, with
                                                               each piece alone, and with all (scratch in DIR)
    python3 .../templ/art.py --check --log DIR/BZDTEMPL.BIN    ...and the guide's run checks and the visibility
                                                               audit on each recorded run

Take every number with BB_CACHE=0: the tool's compile cache does not notice a changed .bba file.

Every line is in the WORLD form (SPEC.md 142.58.89): pixels of the course's own projection, a cell's centre (wx,
wy) on a floor z units up at (16 (wx - wy), 8 (wx + wy) + 8 - 8 z).

`palette 2 ground 1` (BAY's), by index: 0 the dark ground's BLUE on the CGA (every edge, and "black" paint), 1 light
CYAN (the course's water, and the `plus` channel's own ink), 2 light RED (its sandstone's faces), 3 WHITE.  On the
Hercules 0 is black, 1 and 2 one grey checker, 3 white - so every form is carried by white and black as well
(artkit's rule).  Paint has no depth over the void (SPEC.md 142.23.2); on a floor top or a face it takes that
surface's depth, so every piece here lies on a top or a face, and none on a prop's own tile.

THE ROOM (TEMPL.md 9): LZ4 binds first - 13,989 before the art, and the brief lets the art and the clock spend about
2,500 of it (to about 16,500) and no more; the binding form (the 8-byte identity form plus the song) had 14,590 spare.
The pieces are drawn to REPEAT where they can (a column's flutes are the same on every block of its face), because a
picture block that repeats is stored once: a piece's price is the blocks it makes UNIQUE, not the tiles it covers."""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

A.PALS[2] = ((0, 0, 170), (85, 255, 255), (255, 85, 85), (255, 255, 255))   # palette 2, bright, ground 1 (blue)

ZB, ZW, ZT, ZM, ZH = 2, 5, 7, 9, 11                   # (sketch.py) the bed and undercroft, water, terrace, tiers
ZA, ZD = 8, 5.5                                        # the altar, the shrine's dais

# the places the art must leave alone (templ.bbc): every prop's tile, each clock's, the start, the flags, both pads
# and the cup - so --check can say no piece is ON one
KEEP_CLEAR = ([((25, 12), ZH), ((28, 12), ZH), ((28, 32), ZB), ((8, 13), ZA), ((10, 14), ZA),     # start, clocks, cup
               ((24, 21), ZT), ((22, 33), ZB), ((18, 20), ZT),                                     # the flags
               ((19, 29), ZD), ((28, 22), ZT),                                                     # the pads
               ((24, 25), ZW), ((25, 28), ZW), ((27, 26), ZW),                                     # urns, spout
               ((28, 33), ZB), ((26, 34), ZB), ((30, 23), ZB), ((30, 23), ZT)]                     # plate, glass, lift
              + [((x, 36), ZB) for x in (25, 26, 27)]                                              # the lodestones
              + [((x, y), ZB) for x in range(29, 32) for y in range(25, 30)]                       # the spikes
              + [((x, y), ZT) for x in list(range(19, 22)) + list(range(14, 17)) for y in (19, 20)]   # the bridges
              + [((x, y), ZT) for x in range(9, 12) for y in range(19, 22)])                       # the sun disc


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


# ---- 1. the SIGN: the plate's glyph at both ends of its link (the course's idea: the plate lowers the bridge) ---------
# The tool draws the `plus` channel's glyph into the PLATE's own top and onto the switched BRIDGE's plaque (SPEC.md
# 142.41.1 D5): a black + on white.  The sign repeats that very glyph, larger, on a cyan seal (the plus channel's ink)
# set in the floor at the bridge's foot on the terrace - in sight from the start - and on the causeway's last stone
# before the plate, and once more upright on the pier lantern's face across the gap: the same mark where the bridge
# is and where the plate is, which is the whole of what the player must read.
_PLUS = ("..KKK..",                                     # the plate's own glyph: a white + edged in black
         "..KWK..",
         "KKKWKKK",
         "KWWWWWK",
         "KKKWKKK",
         "..KWK..",
         "..KKK..")


def seal(u, v):
    """a cyan diamond seal - the plate's own shape, a tile's diamond - in a red band and a black rim (the glyph goes
    on it upright)"""
    d = max(abs(u - 0.5), abs(v - 0.5))
    if d < 0.27:
        return C
    if d < 0.34:
        return M
    if d < 0.39:
        return K
    return None


def plus_at(s, wx, wy, z):
    s.floor(wx, wy, z, seal)
    cx, cy = s.tile(wx, wy, z)
    s.pat(_PLUS, cx - 3, cy - 3)


def link():
    s = sheet()
    plus_at(s, 22, 20, ZT)                         # the terrace: the drawbridge's foot (the start looks at it)
    plus_at(s, 27, 33, ZB)                         # the causeway's last stone, before the plate
    cx, cy = s.tile(18, 19, ZT + 3)                # the pier's lantern, its +x face toward the terrace: a plaque
    s.pat(("KKKKKKKKK", "KWWWWWWWK", "KWWWKWWWK", "KWWWKWWWK", "KWKKKKKWK", "KWWWKWWWK", "KWWWKWWWK",
           "KWWWWWWWK", "KKKKKKKKK"), cx + 3, cy + 10)   # the tool's own plaque, a black + on white, larger
    return s


# ---- 2. the SHRINE: a sun-and-water inlay on the dais, the relic's; glyph columns on the obelisks ----------------
def inlay(u, v):
    """a red border inlaid round each of the dais' stones, a white lozenge in its middle"""
    d = max(abs(u - 0.5), abs(v - 0.5))
    if 0.36 <= d < 0.43:
        return M
    if abs(u - 0.5) + abs(v - 0.5) < 0.16:
        return W
    return None


_GLYPHS = (("..K..", ".K.K.", "..K..", "KKKKK", "..K.."),       # an ankh
           ("KKKKK", "K...K", "KKKKK", ".....", "K.K.K"),       # a shrine over the water's ripples
           (".KK..", "K..K.", ".KK.K", "...KK", "....."),       # a ball, rolling
           ("K.K.K", ".K.K.", "K.K.K", ".K.K.", "....."),       # water
           (".KKK.", "K.K.K", "KKKKK", "K.K.K", ".KKK."))       # the sun


def glyphs(seed):
    def fn(i, d):
        if i in (2, 13) and d > 2:
            return W                               # the cartouche's sides (white: the faces are dithered)
        if not (4 <= i <= 8) or d < 3:
            return None
        k, r = divmod(d - 3, 7)
        if r >= 5:
            return None
        g = _GLYPHS[(k + seed) % len(_GLYPHS)]
        ch = g[r][i - 4]
        return W if ch == "K" else None
    return fn


def shrine():
    s = sheet()
    for (wx, wy) in ((17, 28), (18, 28), (17, 29), (18, 29), (17, 30), (18, 30)):
        s.floor(wx, wy, ZD, inlay)
    rface(s, 16, 28, ZW + 6, 5.5, glyphs(0))          # the obelisks' faces toward the dais
    rface(s, 16, 30, ZW + 6, 5.5, glyphs(2))
    return s


# ---- 3. the LODESTONES: dark iron faces with a white ring glyph ------------------------------------------------
def iron(i, d):
    ring = ((i - 7.5) / 4.0) ** 2 + ((d - 7.5) / 4.5) ** 2
    if 0.55 <= ring <= 1.0:
        return W                                   # the ring cut in each stone
    return K if (i + d) & 1 else None              # the iron's dark, a dither over the stone's red


def lodestones():
    s = sheet()
    for x in (25, 26, 27):
        lface(s, x, 36, ZB, 2, iron)
    return s


# ---- 4. the SUN on the altar: rays round the bowl --------------------------------------------------------------
SUN = (10.5, 14.5)


def sunrays(wx, wy):
    def fn(u, v):
        X, Y = wx + u - SUN[0], wy + v - SUN[1]
        r = math.hypot(X, Y)
        if r < 0.85 or r > 2.45:
            return None
        if 0.9 <= r < 1.05:
            return K                               # the bowl's ring
        a = (math.atan2(Y, X) / (2 * math.pi) * 16.0) % 1.0
        if r < 2.3 and (a < 0.22 or a > 0.78):
            return W if r < 1.8 else M             # a ray: white, its tip red
        if 1.05 <= r < 1.2:
            return M
        return None
    return fn


def altar():
    s = sheet()
    for wx in range(8, 13):
        for wy in range(12, 17):
            if (wx, wy) in ((8, 12), (12, 12), (8, 16), (12, 16), (10, 14), (8, 13)):
                continue                           # the octagon's cut corners, the bowl, the clock
            s.floor(wx, wy, ZA, sunrays(wx, wy))
    return s


# ---- 5. the COLONNADE: flutes down its three columns -----------------------------------------------------------
def flutes(i, d):
    if d in (3, 4):
        return K                                   # the capital's line
    if d > 6 and i % 4 == 2:
        return K                                   # a flute
    return None


def colonnade():
    s = sheet()
    for (x, h) in ((23, 5), (25, 7), (27, 5)):
        lface(s, x, 11, ZH + h, h, flutes)       # (the left faces only: on the right faces' dither a flute
        #                                               does not show, so it would be bytes for nothing)
    return s


# ---- the pieces -> their files and `art` lines ------------------------------------------------------------------
PIECES = (("templ_link", link, "THE SUNKEN TEMPLE: the plate's + at the drawbridge's foot, before the plate, and on the "
                               "pier's lantern (templ/art.py)"),
          ("templ_shrine", shrine, "THE SUNKEN TEMPLE: the shrine's inlaid dais and the glyphs on its obelisks "
                                   "(templ/art.py)"),
          ("templ_iron", lodestones, "THE SUNKEN TEMPLE: the lodestones' iron faces (templ/art.py)"),
          ("templ_sun", altar, "THE SUNKEN TEMPLE: the sun's rays round the altar's bowl (templ/art.py)"),
          ("templ_cols", colonnade, "THE SUNKEN TEMPLE: the colonnade's flutes (templ/art.py)"))
STRUCK = ()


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
    text = open(os.path.join(A.COURSES, "templ.bbc")).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: templ.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(os.path.join(A.COURSES, "templ.bbc"))
    song = len(B._music()[1][B.course_song(c)])
    f8 = B.one_part_len(B._nosong(c.model), 8)
    print("art.py: ONE part %d bytes in RAM (this compile; of 65,024); THE FORM THAT BINDS, its 8-byte identity form "
          "%d plus the song's %d: %d (%d to spare); %d blocks; %d occluder masks of 256, %d records; LZ4 %d without "
          "the song (`--sizes` adds it)" % (
              len(c.cga), f8, song, f8 + song, 65024 - f8 - song, len(c.blocks), len(c.masks), len(c.records),
              sum(B.packed_len(x, "lz4") for x in (c.sstored or [c.stored]))))
    return c


def price(out, only=None):
    """the course compiled with no art, with each piece alone and with every piece: blocks, masks, records, the
    part, its 8-byte identity form and LZ4 (the play compile, no song), two compiles at a time"""
    from multiprocessing import Pool
    text = open(os.path.join(A.COURSES, "templ.bbc")).read()
    names = [n for n, _f, _c in PIECES if n not in STRUCK]
    jobs = [("none", ())] + [(n, (n,)) for n in names] + [("all", tuple(names))]
    if only:                                           # (a shared machine: the rows asked for alone)
        jobs = [j for j in jobs if j[0] in only]
    os.makedirs(out, exist_ok=True)
    args = []
    for tag, keep in jobs:
        t = "\n".join(ln for ln in text.split("\n")
                      if not (ln.startswith("art templ_") and ln.split()[1][:-4] not in keep))
        path = os.path.join(out, "templ-%s.bbc" % tag)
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
                 "ident8": B.one_part_len(B._nosong(c.model), 8), "lz4": sum(B.packed_len(x, "lz4") for x in sh)}


# the crops art-pieces.png shows: (a cell and its height, the crop's width and height in px)
BOXES = (((21, 20, ZT), 120, 80), ((27, 33, ZB), 90, 70), ((17, 29, ZD + 2), 100, 100), ((26, 36, ZB - 1), 100, 70),
         ((10, 14, ZA), 150, 100), ((25, 11, ZH + 3), 110, 100))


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
        print("art.py: templ compiles at X0 %d, Y0 %d; every piece placed, none on the play's places" % (c.x0, c.y0))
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
            print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=2))
            print(A.picture_png(c, out, pal=2))
