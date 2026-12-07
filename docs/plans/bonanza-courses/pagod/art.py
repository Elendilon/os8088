#!/usr/bin/env python3
"""PORCELAIN PAGODA's art (PAGOD; ART.md is the write-up, CLOCKS.md the clocks): a handful of pieces of PAINT,
each a file of its own (apps/bonanza/courses/pagod_*.bba) and a line of its own in pagod.bbc, which pagod/sketch.py
writes from lines() here - so a re-emitted course keeps its art and any piece is struck by naming it in STRUCK.
Host only; nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE and the `.bba`
files it writes are committed (manor/art.py is the shape):

    python3 docs/plans/bonanza-courses/pagod/art.py            write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/pagod/art.py --check    ...and compile the course: every line is in it as
                                                               printed, no piece covers a place the play needs
    python3 docs/plans/bonanza-courses/pagod/art.py --png OUT  ...and OUT/picture-cga.png, picture-herc.png and
                                                               OUT/art-pieces.png (each piece in place, both cards)
    BB_CACHE=0 python3 .../pagod/art.py --price DIR [ROWS]     what each piece costs: the course with no art, with
                                                               each piece alone, and with all (scratch in DIR)
    python3 .../pagod/art.py --check --log DIR/BZDPAGOD.BIN    ...and the guide's run checks and the visibility
                                                               audit on each recorded run

Take every number with BB_CACHE=0: the tool's compile cache does not notice a changed .bba file.

Every line is in the WORLD form (SPEC.md 142.58.89): pixels of the course's own projection, a cell's centre (wx,
wy) on a floor z units up at (16 (wx - wy), 8 (wx + wy) + 8 - 8 z).

`palette 2` (mode 5's, bright, the black ground), by index: 0 black, 1 light CYAN (the cobalt of blue-and-white
porcelain), 2 light RED (lacquer, the ember), 3 WHITE (the porcelain).  On the Hercules 0 is black, 1 and 2 one grey
checker, 3 white - so every form is carried by white and black as well (artkit's rule).  Paint has no depth over
the void (SPEC.md 142.23.2); on a floor top or a face it takes that surface's depth, so every piece here lies on a
top or a face.

THE TWO THINGS A PLAYER MUST READ (the brief): WHERE THE SMOKE COLUMN IS - falling outside it shatters the vase -
and that the two glazed eaves are taken SLOWLY.  Those two pieces were drawn first (`smoke`, `eaves`); the rest
make the place the place.  THE ROOM (PAGOD.md section 9): LZ4 14,460 with the song, the coordinator's line about
16,500, so about 2,000 to spend with the clock; the binding form 13,150 under 65,024; 127 masks."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

A.PALS[2] = ((0, 0, 0), (85, 255, 255), (255, 85, 85), (255, 255, 255))     # palette 2, bright, the black ground

# (sketch.py) the heights and places, in course cells (the sketch's X(n) = 10 + n, Y(n) = 12 + n)
ZG, Z1, Z2, Z3L, Z3, Z4, Z5, ZP, ZC = 2, 5, 8, 11, 12, 14.5, 17, 10, 4
PAD = (16, 16)
TOWER = (28, 5)                                        # the burner's tower: cells 28 - 30 x 5 - 7, top z 10
COLUMN = (28, 30)                                      # the smoke's region in x (28 <= x <= 30: cells 28 and 29)
BURNER = (29, 10)
SHRINE = ((27, 25), (27, 26))                          # the shrine's wall, top z 5 over the garden's z 2
GATEPOST = (24, 30)                                    # top z 5 over the yard's z 2

# the places the art must leave alone (pagod.bbc): every prop's tile, each clock's, the start, the flags and the
# cup - so --check can say no piece is ON one
KEEP_CLEAR = ([((15, 26), Z1), ((12, 26), Z1), ((14, 25), Z1)]                    # the lanterns, the spring
              + [((17, 24), Z2), ((17, 23), Z2), ((20, 23), Z2), ((22, 21), Z2)]   # flag 0, a lantern, the lift, clock
              + [((13, 19), Z4), ((10, 20), Z4), ((11, 20), Z4), ((9, 22), Z4)]    # a lantern, the cannon, flag 1
              + [(PAD, Z5), ((15, 12), Z5)]                                       # the glass pad, the finial's clock
              + [((19, y), Z3 - 1) for y in range(8, 12)] + [((19, 13), Z3)]      # the beam, flag 2
              + [((x, 6), ZP) for x in range(22, 28)] + [((28, 6), ZP), ((30, 5), ZP)]   # the screen, flag 3, clock
              + [(BURNER, ZC), ((27, 15), ZC), ((27, 18), ZC)]                    # the burner, the chimes' posts
              + [((29, 25), ZG), ((24, 32), ZG), ((29, 33), ZG)])                 # the cup, the start, the clock


def sheet():
    return A.Sheet(0, 0)


def rface(s, wx, wy, z, h, fn):
    """paint on a block's RIGHT (+x) face under the top at z, h units of it: fn(i, d) -> ink or None, i 1 - 14
    across from the near corner, d 1 - 8h - 2 down from the top edge (its outline left alone)"""
    cx, cy = s.tile(wx, wy, z)
    for i in range(1, 15):
        e = cy + 8 - (i + 1) // 2
        for d in range(1, int(8 * h) - 1):
            ink = fn(i, d)
            if ink is not None:
                s.put(cx + i, e + d, ink)


def lface(s, wx, wy, z, h, fn):
    """the same on the LEFT (+y) face: i 1 - 14 across from the far (left) corner to the near one"""
    cx, cy = s.tile(wx, wy, z)
    for i in range(1, 15):
        e = cy + (i + 1) // 2
        for d in range(1, int(8 * h) - 1):
            ink = fn(i, d)
            if ink is not None:
                s.put(cx - 16 + i, e + d, ink)


def toward_y(fn):
    """turn a kit arrow (pointing to u = 0, -x) to point +y, down the screen's left"""
    return lambda u, v: fn(1.0 - v, u)


# ---- 1. the SMOKE: where the column rises (the great fall is ridden down it, and only down it) -------------------
def _wisp(seed):
    """smoke rising up a face: a curling ribbon of white over a cyan haze, i across, d down from the top"""
    import math

    def fn(i, d):
        c = 7.5 + 3.6 * math.sin((d + seed) * 0.33) + 1.4 * math.sin((d + 2 * seed) * 0.91)
        r = abs(i - c)
        if r < 1.0:
            return W
        if r < 2.2 and (i + d) & 1:
            return C
        if r < 3.4 and (i + d) % 4 == 0:
            return C
        return None
    return fn


def smoke_pool(u, v):
    """on the court round the burner: the smoke's foot, a ring of haze with white puffs - the column's floor"""
    k = int(u * 16) + 3 * int(v * 16)
    if (int(u * 16) + int(v * 8)) % 3 == 0 and k % 5 < 2:
        return W
    if (int(u * 32) + int(v * 16)) & 1 and k % 3 == 0:
        return C
    return None


def smoke():
    s = sheet()
    for i, x in enumerate(range(COLUMN[0], COLUMN[1])):   # the tower's front (+y) face over the column: 6 units
        lface(s, x, TOWER[1] + 2, ZP, 6, _wisp(7 * i))     # of smoke rising past the leap
    for x in range(COLUMN[0], COLUMN[1]):                  # LEAP HERE: an arrow on each of the column's two tiles
        s.floor(x, TOWER[1] + 2, ZP, toward_y(A.arrow))    # at the tower's edge, pointing into the smoke
    for (x, y) in ((28, 9), (29, 9), (28, 10), (28, 11), (29, 11)):
        s.floor(x, y, ZC, smoke_pool)                      # its foot on the court, round the burner
    return s


# ---- 2. the EAVES' LIPS: take the two drops SLOWLY (at speed the vase skids over both and shatters) ---------------
def rim(i, d):
    """a black and white CAUTION band checked along the top of a drop's face (it reads on both cards: on the
    Hercules the face's red is a grey checker), a red line under it"""
    if d <= 6:
        return K if ((i - 1) // 4 + (d - 1) // 3) & 1 else W
    if d == 7:
        return M
    return None


def slow_bars(u, v):
    """the lip's top: three black bars across the way, ladder-fashion, edged in white (a speed hump: SLOW)"""
    if v < 0.12 or v > 0.88:
        return None
    for c in (0.52, 0.68, 0.84):                   # toward the drop's edge (u = 1, +x)
        t = u - c
        if -0.05 <= t < 0.05:
            return K
        if -0.08 <= t < -0.05 or 0.05 <= t < 0.08:
            return W
    return None


def eaves():
    s = sheet()
    for y in (16, 17):                             # roof 5's edge by the pad: its +x face, 2.5 units down to roof 4
        rface(s, 16, y, Z5, 2.5, rim)
    s.floor(16, 17, Z5, slow_bars)                 # (the pad's own tile is the pad's: the bars beside it)
    for y in (16, 17, 18):                         # roof 4's glazed eave: its lip and its +x face, 2.5 to roof 3
        rface(s, 18, y, Z4, 2.5, rim)
        s.floor(18, y, Z4, slow_bars)
    return s


# ---- 3. the SHRINE: a lacquered front, paper doors and a tiled roof over the cup ------------------------------
def shrine_front(i, d):
    """the shrine's face toward the cup: red pillars at each end, white paper doors in a black lattice between"""
    if d <= 3:
        return C if d != 3 else K                  # the cobalt lintel
    if i <= 2 or i >= 13:
        return M if i in (2, 13) else W            # the lacquer pillars, lit on their left
    if d >= 21:
        return K                                   # the step's shadow
    if i in (3, 12) or d in (4, 20) or i == 8 or (d - 4) % 5 == 0 or i in (5, 10):
        return K                                   # the lattice
    return W                                       # the paper


def roof_tiles(u, v):
    """cobalt roof tiles in rows along y, the ridge white"""
    if u < 0.16:
        return W
    return C if int(v * 6) % 2 == 0 or (u * 5) % 1.0 < 0.18 else None


def shrine():
    s = sheet()
    for (x, y) in SHRINE:
        rface(s, x, y, ZG + 3, 3, shrine_front)
        s.floor(x, y, ZG + 3, roof_tiles)
    return s


# ---- 4. the GATE's POST: a lacquered torii post at the start ----------------------------------------------------
def post_face(lit):
    def fn(i, d):
        if 3 <= d <= 5:
            return K                               # the black collar under its cap
        if d < 3:
            return W
        if lit and i <= 3:
            return W
        return M if lit or (i + d) & 1 else K
    return fn


def gate():
    s = sheet()
    x, y = GATEPOST
    lface(s, x, y, ZG + 3, 3, post_face(True))
    rface(s, x, y, ZG + 3, 3, post_face(False))
    s.floor(x, y, ZG + 3, lambda u, v: K if 0.3 < u < 0.7 and 0.3 < v < 0.7 else None)
    return s


# ---- 5. the GLAZE: a cobalt wave band under each roof's outer edge - the roofs as blue-and-white porcelain ------
def wave(i, d):
    """a white glaze over a cobalt sea, the waves' crests one a tile, a black line under: the top 7 rows of a face
    (on the Hercules white over the grey checker)"""
    import math
    crest = 3.0 + 1.6 * math.cos((i - 1) * math.pi / 7.0)
    if d <= 7:
        if d < crest:
            return W
        return C if d < 7 else K
    return None


OX, OY = 10, 12
ROOFS = ((15, Z1), (13, Z2), (11, Z3), (9, Z4), (7, Z5))
GLAZE_SKIP = {(18, 16), (18, 17), (18, 18), (16, 16), (16, 17), (22, 21)}   # the eaves' caution rims; the clock


def glaze():
    s = sheet()
    for (S, z) in ROOFS:                           # the descent's side: every roof's +x face but its corners
        x = OX + S - 1
        for y in range(OY + 1, OY + S - 1):
            if (x, y) not in GLAZE_SKIP:
                rface(s, x, y, Z3L if (S == 11 and y >= OY + 9) else z, 1, wave)
    for x in range(OX + 1, OX + 14):               # and the plinth's front, over the garden
        lface(s, x, OY + 14, Z1, 1, wave)
    return s


# ---- 6. KOI in the pond ------------------------------------------------------------------------------------------
_KOI = ("....KKK.........",
        "..KKWWMKKK....KK",
        ".KWWMMMWWWKK.KWK",
        "KWWWMMWWMWWWKWWK",
        ".KMWWWWMMWWKKWK.",
        "..KKWWWWWKK..KK.",
        "....KKKKK.......")


def koi():
    s = sheet()
    cx, cy = s.tile(28, 22, ZG)
    s.pat(_KOI, cx - 8, cy - 3)
    cx, cy = s.tile(29, 21, ZG)
    s.pat(_KOI, cx - 8, cy - 4, flip=True)
    return s


# ---- the pieces -> their files and `art` lines ------------------------------------------------------------------
PIECES = (("pagod_smoke", smoke, "PORCELAIN PAGODA: the incense smoke's column up the burner's tower and round its "
                                 "foot, an arrow into it at each leap tile (pagod/art.py)"),
          ("pagod_eaves", eaves, "PORCELAIN PAGODA: red caution rims and SLOW bars on the two glazed eaves' lips "
                                 "(pagod/art.py)"),
          ("pagod_shrine", shrine, "PORCELAIN PAGODA: the shrine's lacquered front, paper doors and tiled roof "
                                   "(pagod/art.py)"),
          ("pagod_glaze", glaze, "PORCELAIN PAGODA: a cobalt wave band under the roofs' outer edges (pagod/art.py)"),
          ("pagod_gate", gate, "PORCELAIN PAGODA: the gate's lacquered post (pagod/art.py)"),
          ("pagod_koi", koi, "PORCELAIN PAGODA: two koi in the pond (pagod/art.py)"))
STRUCK = ("pagod_gate",)              # (drawn: the post's faces are lacquer red already, so it changes little - ART.md)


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
    text = open(os.path.join(A.COURSES, "pagod.bbc")).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: pagod.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(os.path.join(A.COURSES, "pagod.bbc"))
    song = len(B._music()[1][B.course_song(c)])
    f8 = B.one_part_len(B._nosong(c.model), 8)
    print("art.py: ONE part %d bytes in RAM (this compile; of 65,024); THE FORM THAT BINDS, its 8-byte identity "
          "form %d plus the song's %d: %d (%d to spare); %d blocks; %d occluder masks of 256, %d records; LZ4 %d "
          "without the song (`--sizes` adds it)" % (
              len(c.cga), f8, song, f8 + song, 65024 - f8 - song, len(c.blocks), len(c.masks), len(c.records),
              sum(B.packed_len(x, "lz4") for x in (c.sstored or [c.stored]))))
    return c


def price(out, only=None):
    """the course compiled with no art, with each piece alone and with every piece: blocks, masks, records, the
    part, its 8-byte identity form and LZ4 (no song), two compiles at a time"""
    from multiprocessing import Pool
    text = open(os.path.join(A.COURSES, "pagod.bbc")).read()
    names = [n for n, _f, _c in PIECES if n not in STRUCK]
    jobs = [("none", ())] + [(n, (n,)) for n in names] + [("all", tuple(names))]
    if only:
        jobs = [j for j in jobs if j[0] in only]
    os.makedirs(out, exist_ok=True)
    args = []
    for tag, keep in jobs:
        t = "\n".join(ln for ln in text.split("\n")
                      if not (ln.startswith("art pagod_") and ln.split()[1][:-4] not in keep))
        path = os.path.join(out, "pagod-%s.bbc" % tag)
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
                 "ident8": B.one_part_len(B._nosong(c.model), 8),
                 "lz4": sum(B.packed_len(x, "lz4") for x in sh)}


# the crops art-pieces.png shows: (a cell and its height, the crop's width and height in px)
BOXES = (((17, 17, Z4 + 1), 120, 110), ((29, 8, ZC + 3), 120, 130), ((28, 24, ZG + 1), 120, 100),
         ((22, 17, Z2), 110, 100), ((29, 22, ZG), 70, 50))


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
        print("art.py: pagod compiles at X0 %d, Y0 %d; every piece placed, none on the play's places" % (c.x0, c.y0))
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
