#!/usr/bin/env python3
"""THUNDER FLUME's art (FLUME; ART.md is the write-up, CLOCKS.md the clocks): a handful of pieces of PAINT, each a
file of its own (apps/bonanza/courses/flume_*.bba) and a line of its own in flume.bbc, which flume/sketch.py writes
from lines() here - so a re-emitted course keeps its art and any piece is struck by naming it in STRUCK.  Host only;
nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE and the `.bba` files it writes
are committed:

    python3 docs/plans/bonanza-courses/flume/art.py            write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/flume/art.py --check    ...and compile the course: every line is in it as
                                                               printed, no piece covers a place the play needs, and
                                                               THE FORM THAT BINDS (8-byte identity form + song)
    python3 docs/plans/bonanza-courses/flume/art.py --png OUT  ...and OUT/picture-cga.png, picture-herc.png and
                                                               OUT/art-pieces.png (each piece in place, both cards)
    BB_CACHE=0 python3 .../flume/art.py --price DIR [ROWS]     what each piece costs: the course with no art, with
                                                               each piece alone, and with all (scratch in DIR)
    python3 .../flume/art.py --check --log DIR/BZDFLUME.BIN     ...and the guide's run checks and the visibility
                                                               audit on each recorded run

Take every number with BB_CACHE=0: the tool's compile cache does not notice a changed .bba file.

Every line is in the WORLD form (SPEC.md 141.58.89): pixels of the course's own projection, a cell's centre (wx,
wy) on a floor z units up at (16 (wx - wy), 8 (wx + wy) + 8 - 8 z).

`palette 0 dim ground 1`, by index: 0 the canyon's dark BLUE (every edge, the void - and here the WATER), 1 dim
green, 2 dim red (the trestles' faces), 3 BROWN, the brightest ink the course has: its timber.  On the Hercules 0 is
black, 1 and 2 one grey checker, 3 white - so every form is carried by brown (white) and blue (black) as well
(artkit's rule).  Paint has no depth over the void (SPEC.md 141.23.2); on a floor top or a face it takes that
surface's depth, so every piece here lies on a top or a face.

THE ROOM (FLUME.md section 9): 65 masks of 256, the binding form 11,902 under 65,024, and LZ4 14,543 with the song
against the 90 s class's 18,825.  The brief lets the art spend LZ4 to about 16,500 and asks for masks to be left
alone: every piece here is PAINT (no mask), and the planks are drawn to REPEAT (a pattern fixed to the tile, the
same on every tile), because a picture block that repeats is stored once."""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

A.PALS[0] = ((0, 0, 170), (0, 170, 0), (170, 0, 0), (170, 85, 0))     # palette 0 dim, ground 1 (the blue)

ZT, ZR, ZL, ZV, ZW = 25, 17, 11, 12, 4                 # (sketch.py) the tower, rapids, far side, terrace, basin
PX, PY, PR, PD = 9, 30, 3, 8                           # (sketch.py) the bowl: its centre corner, radius, depth px
TPAD = [(8, 29), (9, 29), (8, 30), (9, 30)]            # the whirlpool's teleport pads
OUTPAD = (13, 34)                                      # ...and where it puts the ball, under the mouth
RUNUP = [(26, 22), (27, 23), (28, 24)]                 # the rapids' diagonal to the broken corner, beside the pads
BOOSTS = [(25, 20), (26, 21), (27, 22), (28, 23)]
BUMPERS = [(23, 22), (25, 24), (27, 19), (28, 20)]
SPEEDPU = (24, 22)
FLAGS = [((23, 19), ZR), ((24, 28), ZL), ((16, 34), ZW)]
CLOCKS = [((12, 8), 21), ((4, 26), 14), ((25, 36), ZW)]
SPIKES = [(x, y) for x in (18, 20, 22) for y in (34, 35, 36)]
SAND_IN = [(12, 28), (12, 29)]                         # the sand's last column, on the run into the bowl


def _cells(x0, y0, x1, y1):
    return [(x, y) for x in range(x0, x1) for y in range(y0, y1)]


# the places the art must leave alone (flume.bbc): every prop's tile, each clock's, the start, the flags and the cup
# - so --check can say no piece is ON one
KEEP_CLEAR = ([(c, ZR) for c in BOOSTS + BUMPERS + [SPEEDPU]] + FLAGS + CLOCKS
              + [((9, 9), ZT), ((24, 35), ZW)] + [(c, ZW) for c in SPIKES]
              + [(c, ZV - 1) for c in TPAD] + [(OUTPAD, ZW)]
              + [(c, ZL) for c in _cells(20, 28, 23, 30) + _cells(15, 28, 18, 30)])     # the two sluices' bridges


def sheet():
    return A.Sheet(0, 0)


# ---- 1. the RUN-UP: chevrons down the screen to the broken corner (FLUME.md 3: hold DOWN, never brake) ------------
def down_chevrons(u, v):
    """floor paint: two bold chevrons pointing DOWN THE SCREEN (to the tile's near corner, u = v = 1) - blue, a
    brown line behind each, so they stand on the green tile and on the Hercules' grey"""
    a, b = (u + v) / 2.0, abs(u - v)
    if b > 0.66:
        return None
    for c in (0.5, 0.85):
        t = a + 0.55 * b - c
        if -0.1 <= t < 0.0:
            return W
        if 0.0 <= t < 0.15:
            return K
    return None


def runup():
    s = sheet()
    for (wx, wy) in RUNUP:
        s.floor(wx, wy, ZR, down_chevrons, margin=0.04)
    return s


# ---- 2. the WHIRLPOOL: foam spiralling down the bowl to its hole (the way on, not a hazard) ----------------------
def bowl_z(r):
    """the bowl's floor (units) at r tiles from its centre: 141.28.4's pit profile, hole half side 1"""
    if r >= PR:
        return ZV
    x = max(0.0, (r - 1.0) / (PR - 1.0))
    return ZV - PD / 8.0 * (1.0 - x * x)


def whirl():
    s = sheet()
    pad = set(TPAD)
    for arm in range(3):                               # three arms of foam, wound in toward the hole
        for k in range(0, 900):
            f = k / 900.0
            r = 2.7 - 1.55 * f                         # from inside the rim to the hole's edge
            th = arm * 2 * math.pi / 3 + 4.2 * f      # turning as it goes in (clockwise on the screen)
            for w in (-0.1, -0.07, -0.04, -0.01, 0.02, 0.05, 0.08):
                rr = r + w * (1.0 - 0.5 * f)
                X, Y = PX + rr * math.cos(th), PY + rr * math.sin(th)
                if max(abs(X - PX), abs(Y - PY)) < 1.1:
                    continue                           # (clear of the pads)
                z = bowl_z(rr)
                x, y = 16 * (X - Y), 8 * (X + Y) - 8 * z      # (a POINT, not a cell's centre)
                s.put(round(x), round(y), K if w > 0.06 else W)     # the foam, its inner edge in the water's blue
    return s


# ---- 3. the WATERFALL down the cliff under the mouth, and its spray on the basin -------------------------------
def falls():
    s = sheet()
    cx, cy = s.tile(13, 33, 14)                        # the cliff's +y face under the mouth: x cx-15 .. cx-2
    top, foot = cy + 36, cy + 80                       # (the mouth's arch ends near +34; the basin is at +80)
    for x in range(cx - 13, cx - 3):
        for y in range(top + (1 if x in (cx - 13, cx - 4) else 0), foot):
            k = (y - 2 * x) % 7 if (x - cx) % 3 else (y + x) % 5
            s.put(x, y, W if k == 0 or (x == cx - 9 and y % 3) else K)
    for (dx, dy) in ((-14, 1), (-12, -1), (-3, -1), (-1, 1), (-16, 3), (1, 3), (-8, 2), (-6, -1)):
        if (cx + dx, foot + dy) not in tile_core(OUTPAD[0], OUTPAD[1], ZW):
            s.put(cx + dx, foot + dy, W)               # the spray where it hits (beside the pad, not on it)
    return s


# ---- 4. the SAND's arrows into the bowl ----------------------------------------------------------------------
def sand_arrows():
    s = sheet()
    for (wx, wy) in SAND_IN:
        s.floor(wx, wy, ZV, A.arrow)
    return s


# ---- 5. PLANKS on the decks: the timber the whole ride is built of -----------------------------------------------
def planks(u, v):
    """boards along x, one blue seam down the tile's middle and a butt joint staggered either side of it - the same
    on every tile, so the checker still reads through"""
    if abs(v - 0.5) < 0.03:
        return K
    if (abs(u - 0.3) < 0.025 and v < 0.5) or (abs(u - 0.75) < 0.025 and v > 0.5):
        return K
    return None


DECKS = {"rapids": (_cells(22, 18, 29, 25), ZR),
         "landing": (_cells(31, 24, 36, 32) + _cells(26, 27, 31, 32) + _cells(23, 28, 26, 30) + _cells(18, 28, 20, 30),
                     ZL),
         "tower": (_cells(8, 8, 12, 11), ZT),
         "dock": (_cells(23, 34, 26, 37), ZW)}


def deck(name):
    def draw():
        s = sheet()
        cells, z = DECKS[name]
        clear = {c for (c, zz) in KEEP_CLEAR} | set(RUNUP)
        for (wx, wy) in cells:
            if (wx, wy) not in clear:
                s.floor(wx, wy, z, planks, margin=0.04)
        return s
    return draw


# ---- 6. the LOG JAM: logs lying on the jam's floor between the pop-up rows -------------------------------------
def logs(u, v):
    """a log lying along y, its bark brown on top and red under, a ring at each sawn end"""
    d = abs(u - 0.5)
    if d > 0.4 or v < 0.06 or v > 0.94:
        return None
    if d > 0.34:
        return K                                       # its outline
    if v < 0.15 or v > 0.85:
        return M if d < 0.16 else W                    # the sawn ends: a ring
    if (u - 0.5) < -0.1:
        return W                                       # the lit side
    return M if int(v * 24) % 3 else K                 # the bark, its furrows


def jam():
    s = sheet()
    for (wx, wy) in [(x, y) for x in (19, 21) for y in (34, 35, 36)]:
        s.floor(wx, wy, ZW, logs, margin=0.02)
    return s


# ---- the pieces -> their files and `art` lines ------------------------------------------------------------------
PIECES = (("flume_runup", runup, "THUNDER FLUME: chevrons down the rapids to the broken corner - keep going (flume/art.py)"),
          ("flume_whirl", whirl, "THUNDER FLUME: foam spiralling down the whirlpool to its hole (flume/art.py)"),
          ("flume_falls", falls, "THUNDER FLUME: the waterfall down the cliff under the mouth (flume/art.py)"),
          ("flume_sand", sand_arrows, "THUNDER FLUME: arrows over the sand into the whirlpool (flume/art.py)"),
          ("flume_deckr", deck("rapids"), "THUNDER FLUME: planks on the rapids' deck (flume/art.py)"),
          ("flume_deckl", deck("landing"), "THUNDER FLUME: planks on the far side and the sluices' piers (flume/art.py)"),
          ("flume_deckt", deck("tower"), "THUNDER FLUME: planks on the tower's top (flume/art.py)"),
          ("flume_deckd", deck("dock"), "THUNDER FLUME: planks on the dock (flume/art.py)"),
          ("flume_jam", jam, "THUNDER FLUME: logs on the jam's floor between the pop-up rows (flume/art.py)"))
STRUCK = ("flume_deckl",)   # (drawn and priced: +465 LZ4, the dearest piece - struck to leave the owner room, ART.md)


def pieces():
    return [(name, fn(), comment) for name, fn, comment in PIECES if name not in STRUCK]


def lines():
    return [s.write(name, comment) + " world" for name, s, comment in pieces()]


def tile_px(wx, wy, z):
    """the projection pixels of a tile's top diamond, its border included"""
    cx, cy = 16 * (wx - wy), int(round(8 * (wx + wy) + 8 - 8 * z))
    return {(x, y) for y in range(cy - 9, cy + 9) for x in range(cx - 17, cx + 17)
            if abs(x + 0.5 - cx) / 17.0 + abs(y + 0.5 - cy) / 9.0 <= 1.0}


def tile_core(wx, wy, z):
    """a tile's top diamond without its border: what a piece BESIDE a prop may not reach into"""
    cx, cy = 16 * (wx - wy), int(round(8 * (wx + wy) + 8 - 8 * z))
    return {(x, y) for y in range(cy - 8, cy + 8) for x in range(cx - 16, cx + 16)
            if abs(x + 0.5 - cx) / 15.0 + abs(y + 0.5 - cy) / 7.0 <= 1.0}


def check(arts):
    """the course carries every line as printed, and no piece covers a place KEEP_CLEAR names"""
    text = open(os.path.join(A.COURSES, "flume.bbc")).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: flume.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_core(cell[0], cell[1], z)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(os.path.join(A.COURSES, "flume.bbc"))
    song = len(B._music()[1][B.course_song(c)])
    f8 = B.one_part_len(B._nosong(c.model), 8)
    print("art.py: ONE part %d bytes in RAM (this compile, no song; of 65,024); THE FORM THAT BINDS, its 8-byte identity "
          "form %d plus the song's %d: %d (%d to spare); %d blocks; %d occluder masks of 256, %d records; LZ4 %d without "
          "the song (`--sizes` adds it)" % (
              len(c.cga), f8, song, f8 + song, 65024 - f8 - song, len(c.blocks), len(c.masks), len(c.records),
              sum(B.packed_len(x, "lz4") for x in (c.sstored or [c.stored]))))
    return c


def price(out, only=None):
    """the course compiled with no art, with each piece alone and with every piece: blocks, masks, records, the
    part, its 8-byte identity form and LZ4 (the play compile, no song), two compiles at a time"""
    from multiprocessing import Pool
    text = open(os.path.join(A.COURSES, "flume.bbc")).read()
    names = [n for n, _f, _c in PIECES if n not in STRUCK]
    jobs = [("none", ())] + [(n, (n,)) for n in names] + [("all", tuple(names))]
    if only:                                           # (a shared machine: the rows asked for alone)
        jobs = [j for j in jobs if j[0] in only]
    os.makedirs(out, exist_ok=True)
    args = []
    for tag, keep in jobs:
        t = "\n".join(ln for ln in text.split("\n")
                      if not (ln.startswith("art flume_") and ln.split()[1][:-4] not in keep))
        path = os.path.join(out, "flume-%s.bbc" % tag)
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
BOXES = (((27, 22, ZR), 150, 110), ((9, 29, ZV), 150, 100), ((13, 34, ZW + 4), 90, 110),
         ((33, 28, ZL), 140, 100), ((20, 35, ZW), 120, 80), ((10, 9, ZT), 110, 70))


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
        print("art.py: flume compiles at X0 %d, Y0 %d; every piece placed, none on the play's places" % (c.x0, c.y0))
        logs_ = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--log"]
        if logs_:                                      # the guide's run checks (G1, G3, G9 - G12, both cards) and the
            import bbcourse as B                       # visibility audit on every RECORDED run (btop/art.py's call)
            print("    " + c.guide_static)
            runs = [(os.path.basename(lg), open(lg, "rb").read()) for lg in logs_]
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
            print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=0))
            print(A.picture_png(c, out, pal=0))
