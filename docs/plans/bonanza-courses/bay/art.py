#!/usr/bin/env python3
"""BROADSIDE BAY's art (BAY; ART.md is the write-up, CLOCKS.md the clocks): a handful of pieces of PAINT, each a
file of its own (apps/bonanza/courses/bay_*.bba) and a line of its own in bay.bbc, which bay/sketch.py writes
from lines() here - so a re-emitted course keeps its art and any piece is struck by deleting it from PIECES.
Host only; nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE and the `.bba`
files it writes are committed:

    python3 docs/plans/bonanza-courses/bay/art.py            write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/bay/art.py --check    ...and compile the course: every line is in it as
                                                             printed, and no piece covers a place the play needs
    python3 docs/plans/bonanza-courses/bay/art.py --png OUT  ...and OUT/picture-cga.png, picture-herc.png and
                                                             OUT/art-pieces.png (each piece in place, both cards)
    BB_CACHE=0 python3 .../bay/art.py --price DIR            what each piece costs: the course with no art, with
                                                             each piece alone, and with all (scratch files in DIR)

Take every number with BB_CACHE=0: the tool's compile cache does not notice a changed .bba file.

Every line is in the WORLD form (SPEC.md 141.58.89): pixels of the course's own projection, a cell's centre (wx,
wy) on a floor z units up at (16 (wx - wy), 8 (wx + wy) + 8 - 8 z), so the pieces stay put whatever the picture's
origin does (the sheet is an artkit Sheet at (0, 0)).

`palette 2 ground 1`, by index: 0 is the night sea's dark BLUE on the CGA (every edge, and "black" paint), 1 light
CYAN, 2 light RED, 3 WHITE.  On the Hercules 0 is black, 1 and 2 one grey checker, 3 white - so every form is
carried by white and black as well (artkit's rule).  Paint has no depth (SPEC.md 141.23.2): a ball is drawn over
it, so a piece that STANDS goes where only the void is behind it, and floor paint goes on a tile no prop draws."""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

A.PALS[2] = ((0, 0, 170), (85, 255, 255), (255, 85, 85), (255, 255, 255))   # palette 2, bright, ground 1 (blue)

# the places the art must leave alone (bay.bbc): every prop's tile and the floor it stands on, each clock's, the
# start, the flags, the cracked planks and both goals - so --check can say no piece is ON one
KEEP_CLEAR = [((40, 35), 4), ((27, 34), 5), ((25, 34), 5), ((36, 36), 4), ((32, 36), 4), ((31, 33), 5),
              ((17, 36), 4), ((8, 32), 6), ((11, 36), 5.5), ((19, 31), 4), ((19, 30), 4), ((19, 29), 4),
              ((18, 26), 4), ((19, 24), 4), ((14, 10), 8), ((11, 10), 8), ((12, 10), 8), ((13, 10), 8),
              ((22, 39), -1), ((38, 31), 4), ((8, 36), 6), ((13, 20), 6), ((25, 48), 0.5)] + \
             [((gx, gy), 6) for gx, gy in ((10, 20), (9, 20), (11, 20), (10, 19), (10, 21))] + \
             [((gx, gy), 0.5) for gx in (22, 23) for gy in (47, 48)]


def sheet():
    return A.Sheet(0, 0)


def ellipse(cx, cy, rx, ry):
    return {(x, y) for y in range(int(cy - ry) - 1, int(cy + ry) + 2) for x in range(int(cx - rx) - 1, int(cx + rx) + 2)
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0}


# ---- 1. the JOLLY ROGER on the galleon's mainmast ---------------------------------------------------------------
MAINMAST = (16, 31, 11)                    # the mast's cell and its top, units (sketch.py: pole(16, 31, ZD + 7))
_ROGER = ("KKKKKKKKKKKKKKKKKK..",          # the RED jack (the pirates' red flag) with a white skull and bones; it
          "KMMMMMMMMMMMMMMMMMKK",          # flies to the screen's right, its fly end ragged
          "KMMMMMMWWWWMMMMMMMMK",
          "KMMMMMWWWWWWMMMMMMK.",
          "KMMMMMWKWWKWMMMMMMMK",
          "KMMMMMWWWWWWMMMMMMK.",
          "KMMMMMMWKKWMMMMMMMMK",
          "KMMMWMMMWWMMMWMMMMK.",
          "KMMMMWWMMMMWWMMMMMMK",
          "KMMMMMMWWWWMMMMMMMK.",
          "KMMMMWWMMMMWWMMMMMMK",
          "KMMMWMMMMMMMMWMMMMK.",
          "KKKKKKKKKKKKKKKKKKK.")


def roger():
    s = sheet()
    mx, my = s.tile(*MAINMAST)
    sx = mx - 1                                # the flagstaff out of the mast's top, a truck ball on it
    for y in range(my - 22, my - 3):
        s.put(sx, y, K)
        s.put(sx + 1, y, W)
    s.pat(("KWK", "KWK"), sx - 1, my - 24)
    s.pat(_ROGER, sx + 2, my - 22)
    return s


# ---- 2. a PENNANT on the Minnow's mast --------------------------------------------------------------------------
MINNOW_MAST = (35, 33, 10)
_PENNANT = ("KKKKK.........",
            "KWWWWKKKKK....",
            "KMMMMWWWWWKKKK",
            "KMMMMMMMMKK...",
            "KKKKKKKK......")


def pennant():
    s = sheet()
    mx, my = s.tile(*MINNOW_MAST)
    for y in range(my - 14, my - 3):
        s.put(mx - 1, y, K)
        s.put(mx, y, W)
    s.pat(_PENNANT, mx + 1, my - 14)
    return s


# ---- 3. a PALM's crown on the beach's stump ---------------------------------------------------------------------
STUMP = (23, 20, 8)                       # sketch.py: wall(23, 20, ...) at ZB + 2


def palm():
    """seven fronds out of the stump's top - a dark silhouette (the beach and the hill behind it are white and
    cyan, so a cyan frond was lost there) with a cyan midrib - and three red coconuts under them"""
    s = sheet()
    cx, cy = s.tile(*STUMP)
    cy -= 3
    leaf, rib = set(), set()
    for ang, ln, droop in ((-168, 24, 1.0), (-128, 18, 0.7), (-88, 14, 0.5), (-50, 18, 0.7), (-12, 24, 1.0),
                           (150, 17, 1.4), (30, 17, 1.4)):
        t = math.radians(ang)
        for k in range(ln + 1):
            f = k / float(ln)
            x = cx + k * math.cos(t)
            y = cy + 0.55 * k * math.sin(t) + droop * 11 * f * f
            wd = 3.0 * math.sin(math.pi * min(1.0, f * 1.1 + 0.08))
            for dy in range(-int(wd) - 1, int(wd) + 2):
                if abs(dy) <= wd:
                    leaf.add((int(round(x)), int(round(y + dy))))
            if 0.1 < f < 0.85:
                rib.add((int(round(x)), int(round(y))))
    for p_ in leaf:
        s.put(p_[0], p_[1], K)
    for p_ in rib:
        s.put(p_[0], p_[1], C)
    s.outline(leaf, W)
    for (dx, dy) in ((-4, 2), (2, 3), (-1, 5)):
        s.pat((".KK.", "KMWK", "KMMK", ".KK."), cx + dx - 2, cy + dy - 1)
    return s


# ---- 4. the TREASURE MAP's trail to the X -----------------------------------------------------------------------
def trail():
    """red dashes across the cove from the path's foot to the X, as a treasure map draws them"""
    s = sheet()
    for wy in (17, 18):
        s.floor(10, wy, 6, lambda u, v: (M if (int(v * 5) % 2 == 0 and abs(u - 0.5) < 0.12) else
                                         (K if (int(v * 5) % 2 == 0 and abs(u - 0.5) < 0.2) else None)))
    return s


# ---- 5. CHEVRONS: take a run at the spring, cross the bridge at speed --------------------------------------------
def run_up():
    s = sheet()
    for wy in (25, 26):                   # the plank's boards before the spring: pointing -y (up the screen right)
        s.floor(19, wy, 4, lambda u, v: A.chevrons(v, u))
    s.floor(15, 10, 8, A.chevrons)        # the hill's end, before the rope bridge: pointing -x
    return s


# ---- 6. the CANNONBALL RACK's shot, beside the steel pad --------------------------------------------------------
SHOT = (12, 36, 5.5)                      # the quarterdeck's front, east of the pad (11, 36)


def shot():
    """a pyramid of cannonballs: three, two, one; dark iron with a white glint"""
    s = sheet()
    cx, cy = s.tile(*SHOT)
    for (dx, dy) in ((-3, 2), (3, 3), (9, 2), (0, -2), (6, -1), (3, -5)):
        ball = ellipse(cx + dx, cy + dy, 3.2, 3.0)
        for (x, y) in ball:
            s.put(x, y, K)
        s.put(cx + dx - 1, cy + dy - 1, W)
        s.put(cx + dx - 2, cy + dy - 1, C)
    return s


# ---- 7. the WRECK: her ribs, and a chest spilled at her stern ---------------------------------------------------
def ribs():
    """four broken ribs curving up and out of the listing deck's open west side, the void behind them"""
    s = sheet()
    for wy, h in ((44.4, 16), (45.2, 22), (46.0, 19), (46.8, 11)):
        z = -1 + 1.5 * (wy - 44) / 3.0
        x0, y0 = (int(round(v)) for v in s.tile(20.95, wy, z))
        for k in range(h):
            f = k / float(h)
            x = x0 - int(round(9 * f * f))
            y = y0 - k
            for i, ink in enumerate((K, W, M, M, K)):
                s.put(x - 2 + i, y, ink)
        s.pat(("KKKKK",), x - 2, y0 - h)
    return s


CHEST = (21, 47, 0.5)
_CHEST = ("...KKKKKKKKKKKK...",
          "..KMMMMMMMMMMMMK..",
          ".KMKMMMMMMMMMKMMK.",
          ".KKKKKKKKKKKKKKKK.",
          "KWWWWWWWWWWWWWWWWK",
          "KMMKMMMMKKKMMMKMMK",
          "KMMKMMMMKWKMMMKMMK",
          "KMMKMMMMMKMMMMKMMK",
          "KWWWWWWWWWWWWWWWWK",
          "KKKKKKKKKKKKKKKKKK")


def chest():
    s = sheet()
    cx, cy = s.tile(*CHEST)
    s.pat(_CHEST, cx - 9, cy - 9)
    s.pat(("..K..", ".KWK.", "KWWWK", ".KWK.", "..K.."), cx + 9, cy - 15)
    return s


# ---- 8. the GATE in the galleon's starboard rail (SPEC.md 141.41.12) --------------------------------------------
GATES = {"gate": "bay_gate"}
_RING = (".#####.", "#######", "##...##", "##...##", "##...##", "#######", ".#####.")   # (keep/art.py's)


def gate():
    """1 cell: the rail's GATE - two low red plank leaves between two white posts, at the rail's own height, and
    over them the RING (the key's channel) on a plaque, as KEEP's gates carry theirs.  The leaves SLIDE apart
    into the posts, so frame 3 is the open gap; the plaque and the posts stay"""
    leaf = {}
    for u in range(0, 16):
        for v in range(0, 11):
            if v in (0, 10) or u in (0, 15) or u in (7, 8):
                ink = K                              # (ink 0 is the sea's blue on the CGA: edges only, or the
            elif v in (4, 5) or v == 9:             # leaves read as holes)
                ink = W                              # the leaves' cross rail and cap
            else:
                ink = M                              # red planks
            leaf[(u, v)] = ink
    posts = {}
    for u in (-2, -1, 16, 17):
        for v in range(0, 15):
            posts[(u, v)] = K if u in (-2, 17) or v == 14 else W
    flat = {}
    for dy in range(-5, 6):                          # the plaque: KEEP's language - the channel's glyph large
        for dx in range(-5, 6):                      # and upright, black on white with a black edge
            if abs(dx) == 5 and abs(dy) == 5:
                continue
            flat[((8, 19), dx, dy)] = K if max(abs(dx), abs(dy)) == 5 else W
    for j, row in enumerate(_RING):
        for i, ch in enumerate(row):
            if ch == "#":
                flat[((8, 19), i - 3, j - 3)] = K
    frames = []
    for sh in (0, 3, 5, 7):
        d = {}
        for (u, v), ink in leaf.items():
            nu = u - sh if u < 8 else u + sh
            if (u < 8 and nu >= 0) or (u >= 8 and nu <= 15):
                d[(nu, v)] = ink
        d.update(posts)
        frames.append((d, flat))
    return A.gate_bba(GATES["gate"], frames, 1,
                      "BROADSIDE BAY's GATE (docs/plans/bonanza-courses/bay/art.py writes this file): two plank\n"
                      "leaves in the galleon's starboard rail, the RING on a plaque over them; the\n"
                      "leaves slide apart into the posts (SPEC.md 141.41.12) - drawn for `along x`; frame 0 shut, 3\n"
                      "open.")


# ---- the pieces -> their files and `art` lines ------------------------------------------------------------------
PIECES = (("bay_roger", roger, None, "BROADSIDE BAY: the red jack on the galleon's mainmast (bay/art.py)"),
          ("bay_pennant", pennant, None, "BROADSIDE BAY: a pennant on the Minnow's mast (bay/art.py)"),
          ("bay_palm", palm, None, "BROADSIDE BAY: a palm's crown on the beach's stump (bay/art.py)"),
          ("bay_trail", trail, None, "BROADSIDE BAY: the treasure map's red trail to the X (bay/art.py)"),
          ("bay_run", run_up, None, "BROADSIDE BAY: chevrons - a run at the spring, speed over the bridge "
                                    "(bay/art.py)"),
          ("bay_shot", shot, None, "BROADSIDE BAY: the cannonball rack's shot by the steel pad (bay/art.py)"),
          ("bay_ribs", ribs, None, "BROADSIDE BAY: the wreck's ribs (bay/art.py)"),
          ("bay_chest", chest, None, "BROADSIDE BAY: a chest at the wreck's stern (bay/art.py)"))


def pieces():
    return [(name, fn(), on, comment) for name, fn, on, comment in PIECES]


def lines():
    gate()
    out = []
    for name, s, on, comment in pieces():
        ln = s.write(name, comment) + " world"
        out.append(ln + (" on %d %d" % on if on else ""))
    return out


def tile_px(wx, wy, z):
    """the picture pixels (world form) of a tile's top diamond, its border included"""
    cx, cy = 16 * (wx - wy), int(round(8 * (wx + wy) + 8 - 8 * z))
    return {(x, y) for y in range(cy - 9, cy + 9) for x in range(cx - 17, cx + 17)
            if abs(x + 0.5 - cx) / 17.0 + abs(y + 0.5 - cy) / 9.0 <= 1.0}


def check(arts):
    """the course carries every line as printed, and no piece covers a place KEEP_CLEAR names"""
    text = open(os.path.join(A.COURSES, "bay.bbc")).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: bay.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _on, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(os.path.join(A.COURSES, "bay.bbc"))
    forms = {r: B.one_part_len(c.model, r) for r in (4, 8)}      # SPEC.md 141.30.4.1: both forms must fit one part
    sh = c.sstored or [c.stored]
    print("art.py: ONE part %d bytes in RAM (of 65,024; the play compile, no song); its 8-byte identity form %d "
          "(%d to spare); %d blocks; %d occluder masks of 256, %d records; LZ4 %d (the 90 s class 18,825)"
          % (len(c.cga), forms.get(8, 0), 65024 - forms.get(8, 0), len(c.blocks), len(c.masks), len(c.records),
             sum(B.packed_len(x, "lz4") for x in sh)))
    return c


def price(out):
    """the course compiled with no art (the gate `style picket`, as before the art step), with each piece alone and
    with every piece: blocks, masks, records, the part, its 8-byte identity form and LZ4 (the play compile, no
    song), two compiles at a time"""
    from multiprocessing import Pool
    text = open(os.path.join(A.COURSES, "bay.bbc")).read()
    names = [n for n, _f, _o, _c in PIECES] + ["bay_gate"]
    jobs = [("none", ())] + [(n, (n,)) for n in names] + [("all", tuple(names))]
    os.makedirs(out, exist_ok=True)
    args = []
    for tag, keep in jobs:
        t = "\n".join(ln for ln in text.split("\n")
                      if not (ln.startswith("art bay_") and ln.split()[1][:-4] not in keep))
        if "bay_gate" not in keep:
            t = t.replace("art bay_gate", "style picket")
        path = os.path.join(out, "bay-%s.bbc" % tag)
        open(path, "w").write(t)
        args.append((tag, path))
    with Pool(2) as pool:
        rows = dict(pool.map(_price1, args))
    base = rows["none"]
    print("%-12s %7s %6s %8s %7s %7s %6s" % ("piece", "blocks", "masks", "records", "part", "ident8", "LZ4"))
    for tag, _k in jobs:
        r = rows[tag]
        print("%-12s %7s %6s %8s %7s %7s %6s" % ((tag,) + tuple(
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


BOXES = ((MAINMAST, 72, 56, -14), (MINNOW_MAST, 48, 40, -8), (STUMP, 72, 56, 0), ((10, 18, 6), 96, 56, 0),
         ((19, 25.5, 4), 64, 48, 0), ((15, 10, 8), 48, 32, 0), (SHOT, 56, 40, -2), ((21.5, 46, 0), 96, 72, -6),
         ((19, 31, 4), 56, 56, -10))


if __name__ == "__main__":
    arts = lines()
    if "--price" in sys.argv:
        price(sys.argv[sys.argv.index("--price") + 1])
        sys.exit(0)
    for ln in arts:
        print(ln)
    if "--check" in sys.argv or "--png" in sys.argv:
        c = check(arts)
        print("art.py: bay compiles at X0 %d, Y0 %d; every piece placed, none on the play's places" % (c.x0, c.y0))
        if "--png" in sys.argv:
            out = sys.argv[sys.argv.index("--png") + 1]
            boxes = []
            for ((wx, wy, z), w, h, dy) in BOXES:
                cx, cy = 16 * (wx - wy) + c.x0, 8 * (wx + wy) + 8 - 8 * z + c.y0 + dy
                boxes.append((int(cx - w // 2), int(cy - h // 2), w, h))
            print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=2))
            print(A.picture_png(c, out, pal=2))
