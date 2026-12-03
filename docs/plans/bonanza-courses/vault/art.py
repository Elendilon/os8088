#!/usr/bin/env python3
"""TREASURE VAULT's art (course 12, VAULT: the owner's hidden course behind CLOCKWORK KEEP's treasury): a handful
of pieces, each a file of its own and a line of its own at the END of apps/bonanza/courses/vault.bbc, so any of
them is struck by deleting one line (the course is the owner's own layout; ART.md is the write-up).  Host only;
nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE and the `.bba` files it
writes are committed:

    python3 docs/plans/bonanza-courses/vault/art.py            write apps/bonanza/courses/vault_*.bba, print the
                                                               `art` lines
    python3 docs/plans/bonanza-courses/vault/art.py --check    ...and compile the course: every piece's line is in
                                                               it as printed, and no piece covers a heart, the
                                                               clock, the spring, a pickup, the start or the goal
    python3 docs/plans/bonanza-courses/vault/art.py --png OUT  ...and OUT/picture-cga.png, picture-herc.png and
                                                               OUT/art-pieces.png (each piece in place, both cards)

Every line is in the WORLD form (SPEC.md 141.58.89): X Y are pixels of the course's own projection, a cell's
centre (wx, wy) on a floor z units up at (16 (wx - wy), 8 (wx + wy) + 8 - 8 z), so the pieces stay on the course
whatever the picture's origin does.  The sheet is therefore an artkit Sheet at (0, 0).

Palette 0's inks by index: 1 GREEN, 2 RED, 3 YELLOW - the vault's walls are red (solid on the left faces, a red
and black dither on the right), its floor a yellow and green chequer.  Gold is the yellow; its shade is the red;
every form has a black edge.  On the Hercules green and red are one grey checker and yellow is white, so every
piece reads there as white gold, black lines and grey shade (artkit's rule: every form in 3 and 0 as well).

The pieces are PAINT (SPEC.md 141.23.2): the door and the alcoves are part of the wall faces they are painted
on, the hoard stands on its floor cell (141.58.88's `on`) and the crown sits on a pillar top no ball reaches."""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, W                                # noqa: E402

G, R, Y = 1, 2, 3                         # palette 0: green, red, yellow (gold)
INK0 = {"K": K, "G": G, "R": R, "Y": Y}
CELL = math.hypot(16, 8)                  # a cell's run along a wall face, in picture pixels (17.9)

# the places the art must leave alone (vault.bbc): the four hearts and the hidden ones, the clock, the spring,
# the jump pickup, the start and the goal - cells and the floor height they stand on, in units
KEEP_CLEAR = [((12, 14), 4), ((14, 14), 4), ((12, 16), 4), ((14, 16), 4), ((10, 14), 4), ((7, 14), 2),
              ((7, 15), 2), ((9, 11), 4), ((8, 7), 9.5), ((13, 7), 8), ((16, 18), 4)] + \
             [((gx, gy), 4) for gx in (17, 18) for gy in (19, 20)]


def sheet():
    return A.Sheet(0, 0)


def pat(s, rows, x, y):
    """a hand-drawn pattern in palette 0's letters (K black, G green, R red, Y yellow, . nothing)"""
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch not in ". ":
                s.put(x + i, y + j, INK0[ch])


# ---- painting on a wall face -----------------------------------------------------------------------------------
def face_y(s, plane, ac, zc, fn, box):
    """paint on the +y faces of a wall row (the plane y = PLANE: the LEFT faces, solid): fn(u, v) -> ink or None,
    u picture px along the face to the screen's right from the point (ac, PLANE) at height zc units, v px up.
    BOX (x0, y0, x1, y1) bounds the pixels tried"""
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            a = (x + 0.5) / 16.0 + plane
            z = (8.0 * (a + plane) - (y + 0.5)) / 8.0
            ink = fn((a - ac) * CELL, (z - zc) * 8.0)
            if ink is not None:
                s.put(x, y, ink)


def face_x(s, plane, bc, zc, fn, box):
    """the same on the +x faces of a wall column (the plane x = PLANE: the RIGHT faces, dithered); u still runs
    to the screen's right, which is toward -y"""
    for y in range(box[1], box[3]):
        for x in range(box[0], box[2]):
            b = plane - (x + 0.5) / 16.0
            z = (8.0 * (plane + b) - (y + 0.5)) / 8.0
            ink = fn((bc - b) * CELL, (z - zc) * 8.0)
            if ink is not None:
                s.put(x, y, ink)


def face_box(plane, cx, zc, rad, along_x):
    """the picture box round a face point (cx along the face, zc up), RAD px each way, generous"""
    x = 16 * ((cx - plane) if along_x else (plane - cx))
    y = 8 * (cx + plane) - 8 * zc
    return int(x - rad - 4), int(y - rad - 16), int(x + rad + 5), int(y + rad + 17)


# ---- 1. the VAULT DOOR -----------------------------------------------------------------------------------------
DOOR_A, DOOR_Z, DOOR_R = 8.0, 11.75, 19.0   # on the back row's faces (y = 5), between the platform and the tops


def door(u, v):
    """a round strongroom door, all GOLD (white on the Hercules, where a green or red leaf would be the wall's own
    grey): a black edge, a rim studded with bolts, a red bevel, and a four-spoked wheel in its middle; two
    hinges stand out on its left"""
    r = math.hypot(u, v)
    R_ = DOOR_R
    if r > R_:
        for hv in (-10.0, 6.0):               # the hinges, on the left of the rim
            if -R_ - 4 <= u <= -R_ + 3 and hv <= v <= hv + 4:
                return K if (u < -R_ - 3 or v < hv + 1 or v > hv + 3) else Y
        return None
    if r > R_ - 1:
        return K
    if r > R_ - 4.5:                          # the rim, a bolt every 30 degrees
        for k in range(12):
            t = k * math.pi / 6 + math.pi / 12
            if math.hypot(u - (R_ - 2.6) * math.cos(t), v - (R_ - 2.6) * math.sin(t)) < 1.15:
                return K
        return Y
    if r > R_ - 5.6:
        return K
    if r > R_ - 7.0:                          # a red bevel inside the rim: the leaf is set back
        return R
    # the wheel: a black ring, four spokes (along the face and up it) and a hub - kept plain: at this size a
    # wheel with knobs and a second ring was a blot
    if 7.0 <= r <= 8.6:
        return K
    if r <= 7.0 and min(abs(u), abs(v)) <= 1.0:
        return K
    if r <= 2.6:
        return K
    return Y


# ---- 2. the ALCOVES on the left wall ---------------------------------------------------------------------------
ALCOVE_Z = 9.5                            # the alcoves' sills, units: well above the clock and the floor
ALCOVES = ((6, "bars"), (8, "heap"), (10, "bars"), (12, "heap"))    # (the pillar (3, y) a face of, its gold)
_BARS = ((-6.4, -2.4, 0), (-1.9, 1.9, 0), (2.4, 6.4, 0), (-4.2, -0.3, 3.2), (0.3, 4.2, 3.2), (-1.9, 1.9, 6.4))


def alcove(kind):
    def fn(u, v):
        """an arched alcove in the wall, black inside, a gold lip round it and a sill under it; in it a pyramid
        of gold bars (3, 2, 1) or a heap of coins"""
        top = 15.0 + math.sqrt(max(0.0, 42.0 - u * u)) * 0.8
        if -1.5 <= v < 0 and abs(u) <= 8.0:
            return Y                          # the sill
        if -2.5 <= v < -1.5 and abs(u) <= 8.0:
            return K
        inside = abs(u) <= 6.5 and 0 <= v <= top
        if not inside:
            if abs(u) <= 7.7 and 0 <= v <= top + 1.3:
                return K if (abs(u) > 7.1 or v > top + 0.8) else Y
            return None
        if kind == "bars":                    # each bar 3 high: a gold face, its right end in red shade
            for (lo, hi, vb) in _BARS:
                if lo <= u <= hi and vb <= v < vb + 2.6:
                    return R if u > hi - 1.0 else Y
            return K
        h = 11.0 * (1.0 - (u / 7.0) ** 2)     # a heap: gold on its left, red on its right, rims every 3 lines
        if v <= h:
            if int(v) % 3 == 2 and int(u + 10 + (int(v) // 3) * 2) % 4 == 0:
                return K
            return Y if u < 1.5 else R
        return K
    return fn


# ---- 3. the HOARD on the arena's back corner -------------------------------------------------------------------
HOARD = (18, 13)                          # the arena's east corner, under the walkway's face; nothing is there
HOARD_Z = 4

_LID = ("....KKKKKKKKKKKKKKKKKK....",      # (keep/treasure.py's chest, in this palette: red planks, gold straps)
        "...KRRRRRRRRRRRRRRRRRRRRK...",
        "...KRKRRRRRRRRRRRRRRRKRRK...",
        "..KRRKRRRRRRRRRRRRRRRKRRRK..",
        "..KKKKKKKKKKKKKKKKKKKKKKKK..")
_BOX = ("KKKKKKKKKKKKKKKKKKKKKKKKKKKK",
        "KYYYYYYYYYYYYYYYYYYYYYYYYYYK",
        "KRRRRKRRRRRRRRRRRRRRRRKRRRRK",
        "KRRRRKRRRRRRRKKKRRRRRRKRRRRK",
        "KRRRRKRRRRRRKKYKKRRRRRKRRRRK",
        "KRRRRKRRRRRRRKYKRRRRRRKRRRRK",
        "KRRRRKRRRRRRRKKKRRRRRRKRRRRK",
        "KYYYYYYYYYYYYYYYYYYYYYYYYYYK",
        "KKKKKKKKKKKKKKKKKKKKKKKKKKKK")
_GLINT = ("...K...", "..KYK..", ".KKYKK.", "KYYYYYK", ".KKYKK.", "..KYK..", "...K...")
_GLINT_S = (".K.", "KYK", ".K.")
_COIN = (".KKK.", "KYYYK", ".KKK.")       # a coin lying flat
_GEM = (".K.", "KGK", ".K.")


def _rnd(*k):
    h = 2166136261
    for v in k:
        h = ((h ^ (v & 0xFFFF)) * 16777619) & 0xFFFFFFFF
        h ^= h >> 13
    return (h & 0xFFFF) / 65536.0


def _floor_pt(a, b, z):
    return 16 * (a - b), 8 * (a + b) - 8 * z


def _rims(s, mask, seed):
    """coins' rims over MASK: little black smiles on a staggered grid (keep/treasure.py's)"""
    xs, ys = [x for x, _y in mask], [y for _x, y in mask]
    for row, y in enumerate(range(min(ys) + 1, max(ys) + 1, 3)):
        for col, x in enumerate(range(min(xs) - 6 + 3 * (row & 1), max(xs) + 1, 5)):
            x += int(_rnd(seed, row, col, 1) * 2)
            rim = [(x - 2, y), (x + 2, y), (x - 1, y + 1), (x, y + 1), (x + 1, y + 1)]
            face = [(x - 1, y - 1), (x, y - 1), (x + 1, y - 1), (x - 1, y), (x, y), (x + 1, y)]
            if all(p in mask for p in rim + face) and _rnd(seed, row, col, 2) > 0.11:
                for p in rim:
                    s.put(p[0], p[1], K)


def hoard():
    """an open chest heaped with coins against the walkway's face, coins and a gem spilled before it, glints over
    it (a heap of coins round its foot, as KEEP's, was hidden by the box on a single cell and read as a face)"""
    s = sheet()
    wx, wy = HOARD
    cx, cy = (int(round(v)) for v in _floor_pt(wx + 0.38, wy + 0.38, HOARD_Z))
    bx, by = cx - 14, cy - 9                  # the box's top-left; its foot a little behind the cell's middle
    pat(s, _LID, bx, by - 9)
    dome = {(x, y) for x in range(bx + 2, bx + 26) for y in range(by - 5, by + 1)
            if ((x - bx - 13.5) / 12.5) ** 2 + ((y - by - 0.5) / 5.5) ** 2 <= 1.0}
    for p in dome:
        s.put(p[0], p[1], Y)
    s.outline(dome)
    _rims(s, dome, 5)
    pat(s, _BOX, bx, by + 1)
    tx, ty = (int(round(v)) for v in _floor_pt(wx + 0.5, wy + 0.5, HOARD_Z))
    for (dx, dy, coin) in ((-6, 2, _COIN), (4, 3, _COIN), (-1, 5, _COIN), (10, 0, _GEM), (-11, -1, _COIN)):
        pat(s, coin, tx + dx - len(coin[0]) // 2, ty + dy - 1)          # spilled on the floor before it
    for gx, gy, big in ((-20, -22, True), (17, -18, False), (6, -30, True)):
        pat(s, _GLINT if big else _GLINT_S, cx + gx - (3 if big else 1), cy + gy - (3 if big else 1))
    return s


# ---- 4. the CROWN on the corner pillar -------------------------------------------------------------------------
CROWN = (4, 4, 16)                        # the vault's back corner: its highest pillar, the void behind it
_CROWN = (".K.....K.....K.",
          "KYK...KYK...KYK",
          ".K.....K.....K.",
          "KYK...KYK...KYK",
          "KYYK.KYYYK.KYYK",
          "KYYYKYYYYYKYYYK",
          "KYYYYYYYYYYYYYK",
          "KKKKKKKKKKKKKKK",
          "KYYRYYYGYYYRYYK",
          "KYRRRYGGGYRRRYK",
          "KYYRYYYGYYYRYYK",
          "KKKKKKKKKKKKKKK")


def crown():
    s = sheet()
    cx, cy = s.tile(*CROWN)
    pat(s, _CROWN, cx - 7, cy + 2 - len(_CROWN))
    pat(s, _GLINT, cx + 9, cy - 22)
    pat(s, _GLINT_S, cx - 14, cy - 15)
    return s


# ---- the pieces -> their files and `art` lines -----------------------------------------------------------------
def pieces():
    """(name, sheet, cell it stands on or None, comment) a piece"""
    out = []
    s = sheet()
    face_y(s, 5, DOOR_A, DOOR_Z, door, face_box(5, DOOR_A, DOOR_Z, DOOR_R + 6, True))
    out.append(("vault_door", s, None, "TREASURE VAULT: the strongroom door on the back wall (vault/art.py)"))
    s = sheet()
    for (py, kind) in ALCOVES:
        face_x(s, 4, py + 0.5, ALCOVE_Z, alcove(kind), face_box(4, py + 0.5, ALCOVE_Z + 1.2, 16, False))
    out.append(("vault_alcoves", s, None, "TREASURE VAULT: four alcoves of gold bars and coins in the left wall\n"
                "(vault/art.py)"))
    out.append(("vault_hoard", hoard(), HOARD, "TREASURE VAULT: an open chest of coins in the arena's east corner\n"
                "(vault/art.py)"))
    out.append(("vault_crown", crown(), None, "TREASURE VAULT: a crown on the corner pillar (vault/art.py)"))
    return out


def lines():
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
    text = open(os.path.join(A.COURSES, "vault.bbc")).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: vault.bbc does not carry `%s`" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _on, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    return B.compile_course(os.path.join(A.COURSES, "vault.bbc"))


BOXES = (("the door", DOOR_A, 5, DOOR_Z, 96, 72), ("the alcoves", 4, 9.5, ALCOVE_Z + 1, 160, 110),
         ("the hoard", 18.4, 13.4, 6.5, 72, 64), ("the crown", 4.5, 4.5, 18, 64, 48))


if __name__ == "__main__":
    arts = lines()
    for ln in arts:
        print(ln)
    if "--check" in sys.argv or "--png" in sys.argv:
        c = check(arts)
        print("art.py: vault compiles at X0 %d, Y0 %d; every piece placed, none on the play's places" % (c.x0, c.y0))
        if "--png" in sys.argv:
            out = sys.argv[sys.argv.index("--png") + 1]
            boxes = []
            for (_cap, wx, wy, z, w, h) in BOXES:
                cx, cy = 16 * (wx - wy) + c.x0, 8 * (wx + wy) - 8 * z + c.y0
                boxes.append((int(cx - w // 2), int(cy - h // 2), w, h))
            print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=0))
            print(A.picture_png(c, out, pal=0))
