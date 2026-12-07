#!/usr/bin/env python3
"""THE ALCHEMIST'S SCALES' art (ALCH.md section 17; ART.md beside this file is the write-up, CLOCKS.md the clocks).
Host only; nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE, and the `.bba`
files it writes (apps/bonanza/courses/alch_*.bba) are committed.  sketch.py imports lines(), so a re-emitted course
keeps them.

    python3 docs/plans/bonanza-courses/alch/art.py              write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/alch/art.py --check      ...and compile the course: every line is in it, no
                                                                piece covers a place the play needs, and the sizes
                                                                (the 8-byte identity form too)
        [--log DEMO ...]                                        ...and the guide's run checks and the visibility
                                                                audit on each log
    python3 docs/plans/bonanza-courses/alch/art.py --png OUT    ...and OUT/picture-cga.png, picture-herc.png and
                                                                OUT/art-pieces.png (each piece, both cards)
    python3 docs/plans/bonanza-courses/alch/art.py --price      what each piece costs alone

Take every number with BB_CACHE=0 (set here): the compile cache keys no .bba file.

Every line is in the WORLD form (SPEC.md 142.58.89): pixels of the course's own projection, a cell's corner (a, b)
at height z at (16 (a - b), 8 (a + b) - 8 z), so the pieces stay put whatever `origin` does.  The inks are the
course's, by index: `palette 1 dim`, so 0 black, 1 dim cyan, 2 dim magenta, 3 light GREY (the brightest ink it
has); on the Hercules 1 and 2 are one grey checker, so every form is carried by 3 (white there) and black.

The pieces are PAINT (SPEC.md 142.23.2): no mask, no record, a block of picture for each 8 x 8 they change.  None
lies on a prop's tile (KEEP_CLEAR: the pads, the flags, the clocks, the Scales, the start, the magnets, the cellar's
goal)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402

A.PALS[1] = ((0, 0, 0), (0, 170, 170), (170, 0, 170), (170, 170, 170))      # palette 1 dim
PAL = 1
ZH = 6                                                 # sketch.py's heights: the hub, the brass steps' landing,
ZW = ZH + 1.0                                          # the cellar
ZC = ZH + 0.5 - 1 - 2

# the places the play needs (alch.bbc), with the floor height each stands on - --check refuses a piece on one
KEEP_CLEAR = [((30, 29), ZH), ((31, 31), ZH), ((29, 34), ZH), ((34, 29), ZH),           # the pads, the start
              ((31, 28), ZH), ((29, 35), ZH), ((28, 29), ZH),                           # flags 0, 3; the clock
              ((30, 25), ZH), ((31, 25), ZH), ((30, 24), ZH + 1), ((31, 24), ZH + 1),   # the Scales' near arm
              ((43, 32), ZC), ((44, 32), ZC), ((43, 33), ZC), ((44, 33), ZC),           # the gold (exit 1)
              ((45, 29), ZC + 0.75), ((45, 30), ZC + 0.75), ((46, 27), ZC)]             # the lodestones, its clock


def sheet():
    return A.Sheet(0, 0)


# ---- the WEIGHTS on the two lanes: the Scales sort the balls by weight, and the lanes say which is which ---------
# A FEATHER on the left lane (glass: so light it is across before the beam moves, onto the HIGH ledge) and an ANVIL
# on the right (steel: it tips the beam at once, down to the LOW ledge), each on the causeway's tile in front of its
# arm of the beam, so the weighing reads before the beam does.  Floor paint, not a sign: a ball rolls over both
ANVIL = ("KKKKKKKKKKKKKKKKKKK...",
         "KWWWWWWWWWWWWWWWWWWKKK",
         "KKKKKKKKKKKKKKKKKKKKKKK",
         ".KKKKKKKKKKKKKKKKKKKK..",
         "...KKKKWKKKKKKKKKK.....",
         "......KWKKKKKKK........",
         "......KWKKKKKKK........",
         ".....KWWKKKKKKKK.......",
         "....KKKKKKKKKKKKKK.....")
# ---- the LEVEL on the brass steps' landing: a ball rolled on from here lays the beam level again ----------------
LEVEL = (".......KKK.......",
         "KKKKKKKKWKKKKKKKK",
         "KWWWWWWWWWWWWWWWK",
         "KKKKKKKKWKKKKKKKK",
         ".K.K...KWK...K.K.",
         "KWWWK.KWWWK.KWWWK",
         ".KKK.KKKKKKK.KKK.")
# ---- the GOLD in the cellar: lead turned to gold, scattered before the secret finish ----------------------------
GOLD = ("........K...............",
        ".......KWK.......K......",
        "........K..KKKKKKWKK....",
        "..........KWWWWWWWWK....",
        ".........KWWWWWWWWK.....",
        "....KKKKKKKKKKKKKKKKKK..",
        "...KWWWWWWWKKWWWWWWWWK..",
        "..KWWWWWWWWKKWWWWWWWWK..",
        ".KKKKKKKKKKKKKKKKKKKKK..",
        ".KMMMMMMMMKKMMMMMMMMMK..",
        ".KKKKKKKKKKKKKKKKKKKKK..")


def feather(s, cx, cy):
    """a FEATHER lying along the lane (screen slope -1/2), its tip up the lane toward the beam: white vanes edged
    black with black barbs, a black shaft, the quill's end bare"""
    import math
    L = 26.0
    p0x, p0y = cx - 11.0, cy + 5.5                  # the quill's end (down the lane)
    dx, dy = 2 / math.sqrt(5), -1 / math.sqrt(5)
    for y in range(cy - 12, cy + 12):
        for x in range(cx - 16, cx + 16):
            qx, qy = x + 0.5 - p0x, y + 0.5 - p0y
            t = (qx * dx + qy * dy) / L
            sd = qx * -dy + qy * dx                     # + below the axis on screen
            if not 0.0 <= t <= 1.0:
                continue
            if t >= 0.22:
                u = (t - 0.22) / 0.78
                w = (3.6 if sd < 0 else 2.6) * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.7
            else:
                w = 0.0
            a = abs(sd)
            if a < 0.75:
                s.put(x, y, A.K)                        # the shaft
            elif a <= w:
                s.put(x, y, A.K if (t * L + a * 1.3) % 3.2 < 0.9 else A.W)    # the vane, its barbs
            elif a <= w + 1.0 and w > 0.5:
                s.put(x, y, A.K)                        # its edge


def placed(rows, wx, wy, z, dy=0):
    """a pattern centred on a tile's top"""
    s = sheet()
    cx, cy = s.tile(wx, wy, z)
    w, h = max(len(r) for r in rows), len(rows)
    s.pat(rows, cx - w // 2, cy - h // 2 + dy)
    return s


PIECES = (("alch_feather", None, (30, 27), ZH, 0,
           "the LEFT lane: a FEATHER - glass is across before the beam moves, onto the high ledge"),
          ("alch_anvil", ANVIL, (31, 27), ZH, -1,
           "the RIGHT lane: an ANVIL - steel tips the beam at once, down to the low ledge"),
          ("alch_level", LEVEL, (29, 24), ZW, -1,
           "the brass steps' landing: a BALANCE level - roll on from here to lay the beam level again"),
          ("alch_gold", GOLD, (43, 30), ZC, 0,
           "the CELLAR: gold - lead into gold, before the secret finish"))


# ---- the pieces -> their files and `art` lines ---------------------------------------------------------------------
def pieces(only=None):
    out = []
    for name, rows, (wx, wy), z, dy, what in PIECES:
        if only and name not in only:
            continue
        if rows is None:
            sh = sheet()
            feather(sh, *sh.tile(wx, wy, z))
        else:
            sh = placed(rows, wx, wy, z, dy)
        out.append((name, sh, "THE ALCHEMIST'S SCALES: %s (alch/art.py)" % what))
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


def check(arts):
    path = os.path.join(A.COURSES, "alch.bbc")
    text = open(path).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: alch.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    B = _B()
    c = B.compile_course(text, fname=path)
    return B, c, sizes(B, c)


def price():
    """each piece alone, all, and none: the course text with `art` lines struck"""
    B = _B()
    path = os.path.join(A.COURSES, "alch.bbc")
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
            z["ident8"] - base["ident8"], z["masks"], z["masks"] - base["masks"], z["lz4"], z["lz4"] - base["lz4"]),
            flush=True)


BOXES = (("the two lanes and the landing", 30, 26, ZH, 128, 96), ("the cellar's gold", 43, 30, ZC, 128, 96))


if __name__ == "__main__":
    arts = lines()
    for ln in arts:
        print(ln)
    if "--price" in sys.argv:
        price()
    if "--check" in sys.argv or "--png" in sys.argv:
        logs = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--log"]
        B, c, d = check(arts)
        print("art.py: part %d, ident8 %d, blocks %d, masks %d, records %d, LZ4 %d, LZB %d (without the song)" % (
            d["part"], d["ident8"], d["blocks"], d["masks"], d["records"], d["lz4"], d["lzb"]))
        if logs:
            print("    " + c.guide_static)
            runs = [(os.path.basename(lg), open(lg, "rb").read()) for lg in logs]
            for card_run in runs:
                try:
                    for ln in B.guide_run_checks(c, [card_run]):
                        print("    " + ln)
                except B.CourseError as e:
                    print("    RED %s: %s" % (card_run[0], str(e).split(": ", 1)[1]))
            for nm, demo in runs:
                print("    %s: %s" % (nm, B.visibility(c, demo=demo)[0][0]))
        if "--png" in sys.argv:
            out = sys.argv[sys.argv.index("--png") + 1]
            boxes = []
            for (_cap, wx, wy, z, w, h) in BOXES:
                cx, cy = 16 * (wx - wy) + c.x0, 8 * (wx + wy) - int(8 * z) + c.y0
                boxes.append((int(cx - w // 2), int(cy - h // 2), w, h))
            print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=PAL))
            print(A.picture_png(c, out, pal=PAL))
