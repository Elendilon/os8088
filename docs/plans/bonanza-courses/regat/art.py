#!/usr/bin/env python3
"""GLACIER REGATTA's art (REGAT.md section 17; ART.md beside this file is the write-up).  Host only; nothing in
`make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE, and the `.bba` files it writes
(apps/bonanza/courses/regat_*.bba) are committed.  sketch.py imports lines(), so a re-emitted course keeps them.

    python3 docs/plans/bonanza-courses/regat/art.py              write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/regat/art.py --check      ...and compile the course: every line is in it,
                                                                 no piece covers a place the play needs, and the
                                                                 sizes (the part, its RECB 8 form with the song,
                                                                 masks, blocks, LZ4) with the clocks as the course
                                                                 names them AND with the clock study's pick
                                                                 (clocks/frames.py's `regatta`) installed
    python3 docs/plans/bonanza-courses/regat/art.py --png OUT    ...and OUT/picture-cga.png, picture-herc.png and
                                                                 OUT/art-pieces.png (each piece, both cards)

Every line is in the WORLD form (SPEC.md 141.58.89, as vault/art.py's): X Y are pixels of the course's own
projection, a cell's corner (a, b) at height z at (16 (a - b), 8 (a + b) - 8 z), so the pieces stay put whatever
the picture's origin does.  The inks are the course's: `palette 1 ground 1`, so ink 0 is the lake's dark BLUE on
the CGA (black on the Hercules), 1 cyan, 2 magenta, 3 white.

The pieces are PAINT (SPEC.md 141.23.2): no mask, no record, a block of picture for each 8 x 8 they change.  None
lies on a prop's tile (a prop draws its own top in every pose: the buoys, the cracks, the fans, the pads)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

PAL = ((0, 0, 170), (85, 255, 255), (255, 85, 255), (255, 255, 255))   # palette 1 on ground 1 (the CGA)
A.PALS[1] = PAL                                        # (the kit's pictures in this course's own inks)
SONG_RAM = 1482                                        # section S, the song's bytes in the part (REGAT.md 16)

# the places the play needs (regat.bbc): pads, flags, the spring, the cup, the clocks' tiles, the buoys, the
# cracks and the fans - cells and the floor height they stand on, in units
KEEP_CLEAR = ([((11, 10), 3.5), ((12, 10), 3.5), ((12, 11), 3.5), ((30, 34), 3), ((32, 34), 3), ((39, 34), 3),
               ((50, 33), 3), ((52, 33), 3), ((39, 22), 3), ((35, 13), 9), ((6, 10), 4.5), ((21, 28), 3),
               ((52, 32), 3), ((49, 28), 3), ((45, 32), 3), ((49, 34), 3), ((30, 29), 3)]
              + [((x, 31), 3) for x in range(25, 30)]
              + [((x, y), 3) for (x, y) in ((34, 33), (35, 33), (37, 33), (33, 34), (34, 34), (35, 34), (36, 34),
                                            (37, 34), (33, 35), (35, 35), (36, 35))])


def sheet():
    return A.Sheet(0, 0)


def proj(a, b, z):
    """a world point (cell corners at integers) -> the projection's pixel"""
    return 16 * (a - b), 8 * (a + b) - 8 * z


# ---- painting on a column's two visible faces ------------------------------------------------------------------
def face(s, wx, wy, z0, z1, fn):
    """paint on the visible faces of the column at cell (wx, wy), from height z0 to z1: the +y face (the screen's
    LEFT face, solid) and the +x face (the RIGHT face, dithered).  fn(side, t, z) -> ink or None: side 'y' or 'x',
    t 0 - 1 along the face from its left end, z in units"""
    for side in ("y", "x"):
        xa, ya = proj(wx, wy + 1, z1) if side == "y" else proj(wx + 1, wy + 1, z1)
        for x in range(int(xa) - 1, int(xa) + 17):
            for y in range(int(ya) - 2, int(ya) + int(8 * (z1 - z0)) + 10):
                if side == "y":                         # plane b = wy + 1: x = 16 (a - b)
                    a, b = (x + 0.5) / 16.0 + wy + 1, wy + 1
                    t = a - wx
                else:                                   # plane a = wx + 1
                    a, b = wx + 1, wx + 1 - (x + 0.5) / 16.0
                    t = (wy + 1) - b
                if not 0.0 < t < 1.0:
                    continue
                z = (8.0 * (a + b) - (y + 0.5)) / 8.0
                if z0 < z < z1:
                    ink = fn(side, t, z)
                    if ink is not None:
                        s.put(x, y, ink)


# ---- 1. the LIGHTHOUSE's stripes --------------------------------------------------------------------------------
TOWER, TOWER_Z = (35, 9), (7.5, 10.0)     # the tower's cell on the plinth, its foot and top (regat.bbc)
BANDS = ((7.95, 8.55), (9.0, 9.6))        # two WHITE bands on its red (magenta) faces: a lighthouse's stripes


def stripes(side, t, z):
    for z0, z1 in BANDS:
        if z0 <= z < z1:
            if z < z0 + 0.13 or z >= z1 - 0.13:
                return K                          # a dark line at each band's edge (the face's own seams)
            if side == "y":
                return W
            return W if t < 0.25 else C           # the shaded face: white turning to cyan (a shaded white)
    return None


# ---- 2. the KEEPER'S COTTAGE: a pitched roof, a lit window -------------------------------------------------------
COTTAGE, COTTAGE_Z = ((32, 8), (33, 8)), 8.5


def roof(u, v):
    """the cottage's top seen from above: a ridge along x, the near slope magenta, the far one in its shade"""
    d = v - 0.5
    if abs(d) < 0.09:
        return W                                  # the ridge
    if abs(d) > 0.44:
        return K                                  # the eaves
    if d > 0:
        return M                                  # the near slope, lit
    return M if int(u * 32 + v * 16) & 1 else K   # the far slope, in shade


def cottage_face(side, t, z):
    """a window on each face: white, lit from inside, a dark cross of glazing bars"""
    if side == "y":
        for c in (0.25, 0.75):                    # the long front: two windows (t over its two cells)
            if abs(t - c) < 0.12 and 7.25 <= z < 7.95:
                return K if abs(t - c) < 0.02 or abs(z - 7.6) < 0.07 or abs(t - c) > 0.09 or z < 7.33 or \
                    z >= 7.87 else W
        if 0.44 <= t <= 0.56 and 6.6 <= z < 7.6:  # ...and a door between them
            return K if t < 0.47 or t > 0.53 or z >= 7.5 else M
    return None


# ---- 3. arrows on the floor: the way to go (artkit's paints) ------------------------------------------------------
def down_right(u, v):
    """chevrons pointing +x (the kit's point to u = 0: flip u)"""
    return A.chevrons(1.0 - u, v)


ARROWS = (("regat_lane", (31, 34), 3, down_right, "the exit lane: STRAIGHT AND FAST over the thin ice (+x)"),
          ("regat_floe1", (45, 28), 3, A.up_arrow, "floe 1's run-up: HOP up the screen to floe 2"),
          ("regat_floe2", (40, 23), 3, A.up_arrow, "floe 2's run-up: up the screen, onto the spring"))


# ---- the pieces -> their files and `art` lines ---------------------------------------------------------------------
def pieces():
    """(name, sheet, comment) a piece"""
    out = []
    s = sheet()
    face(s, TOWER[0], TOWER[1], TOWER_Z[0], TOWER_Z[1], stripes)
    out.append(("regat_tower", s, "GLACIER REGATTA: the lighthouse tower's two white bands (regat/art.py)"))
    s = sheet()
    for (wx, wy) in COTTAGE:
        s.floor(wx, wy, COTTAGE_Z, roof, margin=0.0)
    face_long(s)
    out.append(("regat_cottage", s, "GLACIER REGATTA: the keeper's cottage, a roof and lit windows (regat/art.py)"))
    for name, (wx, wy), z, fn, what in ARROWS:
        s = sheet()
        s.floor(wx, wy, z, fn)
        out.append((name, s, "GLACIER REGATTA: %s (regat/art.py)" % what))
    return out


def face_long(s):
    """the cottage's front (+y) face runs over both its cells: paint it as one face two cells long"""
    (wx0, wy), z1 = COTTAGE[0], COTTAGE_Z
    xa, ya = proj(wx0, wy + 1, z1)
    for x in range(int(xa) - 1, int(xa) + 33):
        for y in range(int(ya) - 2, int(ya) + 40):
            a = (x + 0.5) / 16.0 + wy + 1
            t = (a - wx0) / 2.0
            if not 0.0 < t < 1.0:
                continue
            z = (8.0 * (a + wy + 1) - (y + 0.5)) / 8.0
            if z < z1:
                ink = cottage_face("y", t, z)
                if ink is not None:
                    s.put(x, y, ink)
    wx1 = COTTAGE[1][0]                               # and its east (+x) gable end: one window
    xa, ya = proj(wx1 + 1, wy + 1, z1)
    for x in range(int(xa) - 1, int(xa) + 17):
        for y in range(int(ya) - 2, int(ya) + 40):
            b = wx1 + 1 - (x + 0.5) / 16.0
            t = (wy + 1) - b
            if not 0.0 < t < 1.0:
                continue
            z = (8.0 * (wx1 + 1 + b) - (y + 0.5)) / 8.0
            if abs(t - 0.5) < 0.14 and 7.25 <= z < 7.95:
                s.put(x, y, K if abs(t - 0.5) > 0.1 or z < 7.33 or z >= 7.87 or abs(t - 0.5) < 0.025 else W)


def lines():
    return [s.write(name, comment) + " world" for name, s, comment in pieces()]


def tile_px(wx, wy, z):
    """the projection's pixels of a tile's top diamond, its border included"""
    cx, cy = 16 * (wx - wy), int(round(8 * (wx + wy) + 8 - 8 * z))
    return {(x, y) for y in range(cy - 9, cy + 9) for x in range(cx - 17, cx + 17)
            if abs(x + 0.5 - cx) / 17.0 + abs(y + 0.5 - cy) / 9.0 <= 1.0}


def sizes(B, c):
    sh = c.sstored or [c.stored]
    one8 = B.one_part_len(c.model, 8) + (0 if c.model.get("song") else SONG_RAM)
    return {"part": len(c.cga) + (0 if c.model.get("song") else SONG_RAM), "one8": one8,
            "blocks": len(c.blocks), "masks": len(c.masks), "records": len(c.records),
            "lz4": sum(B.packed_len(x, "lz4") for x in sh)}


def check(arts, frames=False):
    """the course carries every line, no piece covers a place KEEP_CLEAR names; -> (the compile, its sizes)"""
    path = os.path.join(A.COURSES, "regat.bbc")
    text = open(path).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: regat.bbc does not carry `%s`" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    os.environ["BB_CACHE"] = "0"                       # (the compile cache keys neither .bba nor scratch frames)
    import bbcourse as B
    if frames:                                         # the clock study's pick, installed in THIS process only
        sys.path.insert(0, os.path.join(HERE, "clocks"))
        import clockkit
        import frames as F
        clockkit.install(B, F)
        names = iter(n for n, _e in F.CONCEPTS["regatta"])
        text = re.sub(r"^clock (\d+) (\d+)", lambda m: "clock %s %s frame %s" % (m.group(1), m.group(2), next(names)),
                      text, flags=re.M)
    c = B.compile_course(text, fname=path)
    return B, c, sizes(B, c)


BOXES = (("the lighthouse", 35, 10, 8, 128, 128), ("the floes", 43, 26, 3, 200, 128),
         ("the exit lane", 32, 34, 3, 128, 72))


if __name__ == "__main__":
    arts = lines()
    for ln in arts:
        print(ln)
    if "--check" in sys.argv or "--png" in sys.argv:
        for fr in (False, True):
            B, c, d = check(arts, fr)
            print("art.py: %s: part %d (with the song), RECB 8 %d (%d under 65,024), blocks %d, masks %d, records %d,"
                  " LZ4 %d (without the song)" % ("the clock study's pick installed" if fr else "the course as named",
                                                 d["part"], d["one8"], 65024 - d["one8"], d["blocks"], d["masks"],
                                                 d["records"], d["lz4"]))
            if "--log" in sys.argv:                    # the guide's run checks and the visibility audit, in THIS
                lg = sys.argv[sys.argv.index("--log") + 1]  # process: the only way to run them on the scratch frames
                demo = open(lg, "rb").read()
                print("    " + c.guide_static)
                for ln in B.guide_run_checks(c, [(os.path.basename(lg), demo)]):
                    print("    " + ln)
                print(B.visibility(c, demo=demo)[0][0])
            if "--png" in sys.argv and fr:
                out = sys.argv[sys.argv.index("--png") + 1]
                boxes = []
                for (_cap, wx, wy, z, w, h) in BOXES:
                    cx, cy = 16 * (wx - wy) + c.x0, 8 * (wx + wy) - 8 * z + c.y0
                    boxes.append((int(cx - w // 2), int(cy - h // 2), w, h))
                print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=1))
                print(A.picture_png(c, out, pal=1))
