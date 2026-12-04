#!/usr/bin/env python3
"""DRAGON'S SPINE's art (SPINE; ART.md is the write-up, CLOCKS.md the clocks): a handful of pieces of PAINT, each a
file of its own (apps/bonanza/courses/spine_*.bba) and a line of its own in spine.bbc, which spine/sketch.py writes
from lines() here - so a re-emitted course keeps its art and any piece is struck by naming it in STRUCK.  The course
has no gate.  Host only; nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE and
the `.bba` files it writes are committed:

    python3 docs/plans/bonanza-courses/spine/art.py            write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/spine/art.py --check    ...and compile the course: every line is in it as
                                                               printed, no piece covers a place the play needs
    python3 docs/plans/bonanza-courses/spine/art.py --png OUT  ...and OUT/picture-cga.png, picture-herc.png and
                                                               OUT/art-pieces.png (each piece in place, both cards)
    BB_CACHE=0 python3 .../spine/art.py --price DIR [ROWS]     what each piece costs: the course with no art, with
                                                               each piece alone, and with all (scratch in DIR)
    python3 .../spine/art.py --check --log DIR/BZDSPINE.BIN --log DIR/BZDSPINE-SCALE.BIN   ...and the guide's run
                                                               checks and the visibility audit on each recorded run

Take every number with BB_CACHE=0: the tool's compile cache does not notice a changed .bba file.

Every line is in the WORLD form (SPEC.md 141.58.89): pixels of the course's own projection, a cell's centre (wx,
wy) on a floor z units up at (16 (wx - wy), 8 (wx + wy) + 8 - 8 z).

`palette 0 dim`, by index: 0 black (every edge), 1 dim GREEN (the scales), 2 dim RED (the belly), 3 BROWN - the
brightest ink the course has (bone, horn and the eye's iris).  On the Hercules 0 is black, 1 and 2 one grey checker,
3 white - so every form is carried by brown and black as well (artkit's rule).  Paint has no depth over the void
(SPEC.md 141.23.2); on a floor top or a face it takes that surface's depth, so every piece here lies on a top or a
face.

THE ROOM (SPINE.md section 9 and the art brief): the binding form (the 8-byte identity form WITH the song) was
56,376 of 65,024 before the art; spend at most about 2,500 of it and at most about 2,500 LZ4 (12,911 -> about
15,500), leaving the rest for the owner's occluder work.  The pieces REPEAT where they can (a pattern fixed to the
tile, the same on every tile), because a picture block that repeats is stored once: a piece's price is the blocks
it makes UNIQUE, not the tiles it covers.  The one-idea test for each piece: does it make the body read as a
DRAGON (scales, an eye and a brow, teeth, a tail's tip)?"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

A.PALS[0] = ((0, 0, 0), (0, 170, 0), (170, 0, 0), (170, 85, 0))         # palette 0 dim
PAL = 0

ZB, ZW, ZH = 5, 6, 11                                  # (sketch.py) the hip and tail, the withers, the head
VZ = {1: 5, 2: 5.5, 3: 6}                              # the vertebrae
CUP = (23, 5)

# (spine.bbc) the cells the play needs, so --check can say no piece is ON one: every prop's tile, each clock's,
# the start, the flags, the pads, the cup
SPINES = ([(x, 44) for x in range(40, 44)] + [(34, 38), (33, 39), (32, 40), (30, 34), (29, 35), (28, 36), (26, 30),
                                               (25, 31), (24, 32)])
KEEP_CLEAR = ([((x, y), ZB) for (x, y) in SPINES[:4] + SPINES[4:7] + [(43, 45), (38, 44), (37, 41), (41, 42)]]
              + [((x, y), VZ[2]) for (x, y) in SPINES[7:10]] + [((x, y), VZ[3]) for (x, y) in SPINES[10:]]
              + [((22, 27), ZW), ((19, 26), ZW), ((21, 21), 8), ((28, 24), ZW), ((21, 9), ZH), ((17, 5), ZH),
                 (CUP, ZH), ((20, 10), ZH), ((21, 10), ZH)]
              + [((x, y), ZH) for x in range(19, 23) for y in (7, 8)])


def sheet():
    return A.Sheet(0, 0)


def rface(s, wx, wy, z, h, fn):
    """paint on a block's RIGHT (+x) face under the top at z, h units of it: fn(i, d) -> ink or None, i 0 - 15
    across from the near corner, d 0 - 8h - 1 down from the top edge (its outline left alone).  manor/art.py's"""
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


# ---- 1. the EYE: the cup is the dragon's pupil -------------------------------------------------------------------
EYE_C, EYE_L, EYE_W = (23.5, 5.5), 1.55, 0.95          # the almond's centre (world), half its length (x), half width


def eye_fn(wx, wy):
    def fn(u, v):
        X, Y = wx + u, wy + v
        t = (X - EYE_C[0]) / EYE_L
        if abs(t) >= 1.0:
            return None
        half = EYE_W * (1.0 - t * t)
        d = Y - EYE_C[1]
        if CUP[0] - 0.13 <= X < CUP[0] + 1.13 and CUP[1] - 0.13 <= Y < CUP[1] + 1.13:
            return None                                # the cup's own tile and its edge: the iris, the hole its pupil
        if abs(d) <= half - 0.11:
            return M                                   # the red of the eye
        if abs(d) <= half + 0.03:
            return K                                   # the lids' line
        if -half - 0.42 <= d < -half - 0.12:           # the BROW over the upper (-y) lid, horn-brown, ridged
            return K if (d < -half - 0.36 or int(X * 6) % 3 == 0) else W
        return None
    return fn


def eye():
    s = sheet()
    for (wx, wy) in ((22, 4), (23, 4), (24, 4), (22, 5), (24, 5), (22, 6), (23, 6)):
        s.floor(wx, wy, ZH, eye_fn(wx, wy), margin=0.0)
    return s


# ---- 2. SCALES down the body's sides: rows of scales on the faces of the tail, the hip, the back and the withers --
# (not on the tops: a mark on a top reads as a pop-up spike's slits, and the spikes are the course)
_SCALE = ("W.......",
          ".W.....W",
          "..WWWWW.",
          "..KKKKK.")


def face_scales(i, d):
    """rows of scales 8 px across and 4 down, each row half a scale along from the last: a brown rim and a black
    shadow under it, on the face's own red"""
    r = d // 4
    ch = _SCALE[d % 4][(i + (4 if r & 1 else 0)) % 8]
    return None if ch == "." else {"W": W, "K": K}[ch]


FACE_H = 3                                             # a floating slab's face, in units (the picture's: 23 px)
LEFT = ([(39, 45, ZB), (40, 45, ZB), (43, 45, ZB), (38, 45, ZB), (35, 45, ZB), (36, 45, ZB), (37, 45, ZB),
         (32, 40, ZB), (33, 40, ZB), (34, 39, ZB)]
        + [(x, 36, VZ[2]) for x in (28, 29, 30)] + [(x, 32, VZ[3]) for x in (24, 25, 26)]
        + [(x, 28, ZW) for x in (20, 21, 22)])
RIGHT = ([(43, 44, ZB), (43, 45, ZB), (37, 40, ZB), (37, 41, ZB), (37, 42, ZB), (34, 38, ZB), (34, 39, ZB),
          (33, 40, ZB)]
         + [(30, y, VZ[2]) for y in (34, 35, 36)] + [(26, y, VZ[3]) for y in (30, 31, 32)]
         + [(22, y, ZW) for y in (24, 25, 26)])


def back():
    s = sheet()
    for (wx, wy, z) in LEFT:
        lface(s, wx, wy, z, FACE_H, face_scales)
    for (wx, wy, z) in RIGHT:
        rface(s, wx, wy, z, FACE_H, face_scales)
    return s


# ---- 3. TEETH on the snout's side and the fangs ----------------------------------------------------------------
def teeth_fn(i, d):
    """a row of teeth hanging from the face's top edge: brown, black-edged, a tooth every 5 px"""
    k = i % 5
    depth = (0, 4, 5, 4, 0)[k]
    if d <= depth:
        if k == 0 or d == depth:
            return K
        return W
    return None


def fang_fn(i, d):
    """one curved fang down the face, brown, black-edged"""
    c = 7.5 - 0.06 * d * d                             # its axis curves toward the near corner as it goes down
    w = max(0.0, 3.2 - d * 0.22)
    if d > 13:
        return None
    if abs(i - c) <= w - 1:
        return W
    if abs(i - c) <= w:
        return K
    return None


def teeth():
    s = sheet()
    for wy in (8, 9, 10):
        rface(s, 22, wy, ZH, 1, teeth_fn)              # the upper jaw's teeth down the snout's right side
    for wx in (19, 20, 21, 22):
        lface(s, wx, 10, ZH, 1, teeth_fn)              # ...and under its near end (where the neck ramp is not)
    rface(s, 23, 7, ZH + 1.5, 2, fang_fn)              # a fang painted down each fang's face
    lface(s, 18, 7, ZH + 1.5, 2, fang_fn)
    return s


# ---- 4. the TAIL's tip: a spade flat on the air past the leg's end, pointing on down the screen --------------------
SPADE_X, SPADE_Y = (44.1, 46.0), 44.0                  # world: from the leg's far end corner to the spade's point


def spade_fn(wx, wy):
    def fn(u, v):
        X, d = wx + u, abs(wy + v - SPADE_Y)
        t = (X - SPADE_X[0]) / (SPADE_X[1] - SPADE_X[0])
        if t < 0.0 or t >= 1.0:
            return None
        if t < 0.3:
            w = 0.09                                   # the tail's last joint, out of the leg's corner
        else:
            w = 0.6 * (1.0 - t) / 0.7                  # the spade: an arrowhead, its barbs square to the joint
        if d > w:
            return None
        if d > w - 0.08 or t > 0.95 or (t < 0.33 and d > 0.09):
            return K                                   # its edge
        if wy + v < SPADE_Y and d > w - 0.18:
            return W                                   # the lit (far) rim
        return M if d < 0.05 and t > 0.4 else C        # green, a red rib down its middle
    return fn


def spade():
    s = sheet()
    for wx in (44, 45):                                # flat in the leg's top plane, out of its far end's corner
        for wy in (43, 44):
            s.floor(wx, wy, ZB, spade_fn(wx, wy), margin=0.0)
    return s


# ---- 5. RINGS on the horns --------------------------------------------------------------------------------------
def rings(i, d):
    return K if d % 4 == 0 else None


def horns():
    s = sheet()
    for wx in (18, 23):
        rface(s, wx, 3, ZH + 2, 2, rings)
        lface(s, wx, 3, ZH + 2, 2, rings)
    return s


# ---- the pieces -> their files and `art` lines ------------------------------------------------------------------
PIECES = (("spine_eye", eye, "DRAGON'S SPINE: the eye round the cup, its brow (spine/art.py)"),
          ("spine_scales", back, "DRAGON'S SPINE: scales down the sides of the tail, hip, back and withers (spine/art.py)"),
          ("spine_teeth", teeth, "DRAGON'S SPINE: teeth down the snout's side, a fang on each fang (spine/art.py)"),
          ("spine_spade", spade, "DRAGON'S SPINE: the spade at the tail's tip (spine/art.py)"),
          ("spine_horns", horns, "DRAGON'S SPINE: rings on the horns (spine/art.py)"))
STRUCK = ("spine_spade",)        # (drawn and priced: it floats past the leg as an ARROWHEAD, which a player reads as "go here" - ART.md)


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
    text = open(os.path.join(A.COURSES, "spine.bbc")).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: spine.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(os.path.join(A.COURSES, "spine.bbc"))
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
    text = open(os.path.join(A.COURSES, "spine.bbc")).read()
    names = [n for n, _f, _c in PIECES if n not in STRUCK]
    arts = dict((n, s.write(n, c) + " world") for n, s, c in pieces())
    base = "\n".join(ln for ln in text.split("\n") if not ln.startswith("art spine_"))
    jobs = [("none", ())] + [(n, (n,)) for n in names] + [("all", tuple(names))]
    if only:                                           # (a shared machine: the rows asked for alone)
        jobs = [j for j in jobs if j[0] in only]
    os.makedirs(out, exist_ok=True)
    args = []
    for tag, keep in jobs:
        t = base.rstrip("\n") + "\n" + "".join(arts[n] + "\n" for n in keep)
        path = os.path.join(out, "spine-%s.bbc" % tag)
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
BOXES = (((22, 6, ZH), 170, 120), ((29, 37, ZB), 200, 190), ((43, 44, ZB), 130, 90), ((21, 9, ZH), 110, 100))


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
        print("art.py: spine compiles at X0 %d, Y0 %d; every piece placed, none on the play's places" % (c.x0, c.y0))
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
            print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=PAL))
            print(A.picture_png(c, out, pal=PAL))
