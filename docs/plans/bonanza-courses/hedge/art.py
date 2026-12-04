#!/usr/bin/env python3
"""HEDGEHOP GARDENS' art (HEDGE; ART.md is the write-up, CLOCKS.md the clocks): a handful of pieces of PAINT, each a
file of its own (apps/bonanza/courses/hedge_*.bba) and a line of its own in hedge.bbc, which hedge/sketch.py writes
from lines() here - so a re-emitted course keeps its art and any piece is struck by deleting it from PIECES.  The
gate's art is apps/bonanza/courses/gates/hedge_gate.bba (where the tool reads a gate's art, as KEEP's and BAY's).
Host only; nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE and the `.bba`
files it writes are committed:

    python3 docs/plans/bonanza-courses/hedge/art.py            write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/hedge/art.py --check    ...and compile the course: every line is in it as
                                                               printed, no piece covers a place the play needs
    python3 docs/plans/bonanza-courses/hedge/art.py --png OUT  ...and OUT/picture-cga.png, picture-herc.png and
                                                               OUT/art-pieces.png (each piece in place, both cards)
    BB_CACHE=0 python3 .../hedge/art.py --price DIR            what each piece costs: the course with no art, with
                                                               each piece alone, and with all (scratch in DIR)
    python3 .../hedge/art.py --check --log DIR/BZDHEDGE.BIN --log DIR/BZDHEDGE-GOLD.BIN   ...and the guide's run
                                                               checks and the visibility audit on each recorded run
    python3 docs/plans/bonanza-courses/hedge/art.py --camera   each piece's seconds in the window on the route
                                                               demo's run, both cards (KITE's camera.py, world form)

Take every number with BB_CACHE=0: the tool's compile cache does not notice a changed .bba file.

Every line is in the WORLD form (SPEC.md 141.58.89): pixels of the course's own projection, a cell's centre (wx,
wy) on a floor z units up at (16 (wx - wy), 8 (wx + wy) + 8 - 8 z), so the pieces stay put whatever the picture's
origin does (the sheet is an artkit Sheet at (0, 0)).

`palette 0 ground 1`, by index: 0 is the void's dark BLUE on the CGA (every edge, and "black" paint), 1 light
GREEN, 2 light RED, 3 YELLOW.  On the Hercules 0 is black, 1 and 2 one grey checker, 3 white - so every form is
carried by yellow and blue as well (artkit's rule).  Paint has no depth (SPEC.md 141.23.2): a ball is drawn over
it, so a piece that STANDS goes where only the void is behind it, and floor paint goes on a tile no prop draws."""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

A.PALS[0] = ((0, 0, 170), (85, 255, 85), (255, 85, 85), (255, 255, 85))   # palette 0, bright, ground 1 (blue)
G, R, Y = C, M, W                                      # this course's names for inks 1, 2, 3: green, red, yellow

Z = 3                                                  # (sketch.py's) the lawns and paths
# the places the art must leave alone (hedge.bbc): every prop's tile, each clock's, the start, the flags, the
# thorns, the key, the gate and the cup - so --check can say no piece is ON one
KEEP_CLEAR = [((38, 36), Z), ((37, 34), Z), ((37, 38), Z), ((24, 35), Z), ((25, 35), Z), ((26, 35), Z),
              ((24, 36), Z), ((25, 36), Z), ((26, 36), Z), ((24, 37), Z), ((25, 37), Z), ((26, 37), Z),
              ((26, 33), Z), ((22, 39), Z), ((28, 36), Z), ((8, 41), Z), ((10, 33), Z), ((10, 37), Z),
              ((16, 39), Z), ((15, 28), Z), ((13, 24), Z), ((19, 24), Z), ((19, 22), Z), ((19, 27), Z),
              ((16, 21), Z), ((13, 13), 3.0), ((13, 9), 4.0), ((39, 34), Z), ((24, 43), Z), ((11, 30), Z),
              ((18, 15), 2.5)] + [((x, 36), Z) for x in range(13, 20)] + [((13, y), Z) for y in range(30, 36)]


def sheet():
    return A.Sheet(0, 0)


def ellipse(cx, cy, rx, ry):
    return {(x, y) for y in range(int(cy - ry) - 1, int(cy + ry) + 2) for x in range(int(cx - rx) - 1, int(cx + rx) + 2)
            if ((x + 0.5 - cx) / rx) ** 2 + ((y + 0.5 - cy) / ry) ** 2 <= 1.0}


def clipped(s, cells, lit_dx=-0.35):
    """a clipped yew form: green, sun-flecked yellow at its upper left, a blue dither in its shade, a blue edge"""
    xs, ys = [x for x, _y in cells], [y for _x, y in cells]
    mx, my = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
    hw, hh = max(1.0, (max(xs) - min(xs)) / 2.0), max(1.0, (max(ys) - min(ys)) / 2.0)
    for (x, y) in cells:
        u, v = (x + 0.5 - mx) / hw, (y + 0.5 - my) / hh
        if u + v < -0.7 + lit_dx and (x * 3 + y) % 3 == 0:
            ink = Y
        elif u + 0.6 * v > 0.35 and (x + y) & 1:
            ink = K
        elif (x * 5 + y * 3) % 13 == 0:
            ink = K
        else:
            ink = G
        s.put(x, y, ink)
    s.outline(cells, K)


# ---- 1. TOPIARY on the towers: clipped yew finials on the brick piers ---------------------------------------
LOWER_TOWERS = [(25, 29), (29, 29), (33, 29), (37, 29)]   # sketch.py: wall(x, 29, x + 1, 30, Z + 4.5)
GAZEBO_TOWERS = [((11, 5), 7.5, "ball"), ((13, 5), 9.5, "spire"), ((15, 5), 7.5, "ball")]   # ZG + 3.5 / 5.5


def finial(s, wx, wy, z, shape):
    """a clipped yew form standing on a pier's top diamond: a BALL on a short neck, a CONE, or a tiered SPIRE"""
    cx, cy = s.tile(wx, wy, z)
    cells = set()
    if shape == "ball":
        cells |= ellipse(cx, cy - 11, 10.5, 9.5)
        cells |= {(x, y) for y in range(cy - 3, cy + 1) for x in range(cx - 3, cx + 3)}
    elif shape == "cone":
        for y in range(cy - 26, cy + 1):
            hw = 2 + (y - (cy - 26)) * 0.42
            cells |= {(x, y) for x in range(int(cx - hw), int(cx + hw) + 1)}
    else:                                              # spire: three tiers and a ball on top
        for (top, h, w0, w1) in ((cy - 14, 14, 6, 12), (cy - 26, 13, 4, 9), (cy - 36, 11, 2, 6)):
            for y in range(top, top + h):
                hw = w0 + (w1 - w0) * (y - top) / float(h)
                cells |= {(x, y) for x in range(int(cx - hw), int(cx + hw) + 1)}
        cells |= ellipse(cx, cy - 40, 3.5, 3.5)
    clipped(s, cells)


def topiary_lower():
    s = sheet()
    for (wx, wy), shape in zip(LOWER_TOWERS, ("ball", "cone", "ball", "cone")):
        finial(s, wx, wy, Z + 4.5, shape)
    return s


def topiary_gazebo():
    s = sheet()
    for (wx, wy), z, shape in GAZEBO_TOWERS:
        finial(s, wx, wy, z, shape)
    return s


# ---- 2. ROSES climbing the rose walk's two pillars ---------------------------------------------------------
PILLARS = [(18, 26), (18, 23)]                         # sketch.py: wall(18, y, 19, y + 1, Z + 2)


def roses():
    """a climbing rose up each pillar's two faces, inside the pillar's own outline (so a ball behind the pillar is
    behind the roses too): green leaves, a blue stem line, red blooms with a yellow heart"""
    s = sheet()
    for (wx, wy) in PILLARS:
        cx, cy = s.tile(wx, wy, Z + 2)                 # the pillar top's centre
        cy0 = cy                                       # the faces' top edge runs down from the diamond's sides
        for x in range(cx - 14, cx + 14):
            e = cy0 + 8 - abs(x - cx) // 2              # the diamond's lower edge over this column
            for y in range(e + 2, e + 15):
                k = (x * 7 + y * 11 + wy * 5) % 19
                if k in (0, 1, 2, 5, 9, 13):
                    s.put(x, y, G)
                elif k == 7:
                    s.put(x, y, K)
        for (dx, dy) in ((-9, 5), (3, 9), (-3, 12), (9, 6)):
            x, y = cx + dx, cy0 + 8 - abs(dx) // 2 + dy
            s.pat((".KKK.", "KMMMK", "KMWMK", ".KKK."), x - 2, y - 1)
    return s


# ---- 3. the JUMP's arrow: over the tall hedge, straight up the screen --------------------------------------
def jump_arrow():
    s = sheet()
    s.floor(16, 29, Z, A.up_arrow)                     # the tile before the pickup (15, 28) on the gold line's diagonal
    return s


# ---- 4. CHEVRONS to the ha-ha: a running Hop over the ditch -------------------------------------------------
def haha():
    s = sheet()
    for wy in (19, 20):                                # pointing -y (up the screen, right): onto the sand beyond
        s.floor(15, wy, Z, lambda u, v: A.chevrons(v, u))
    return s


# ---- 5. LILY PADS on the pond ------------------------------------------------------------------------------
LILIES = [((16, 35), 0.40, 0.55, True), ((18, 37), 0.55, 0.55, False)]   # by the jetty, where every line passes
#  (four more - (12, 31), (14, 33), (12, 35), (14, 37) - were drawn and struck for the bytes: ART.md)


def lilies():
    """pads on the water beside the stones (the water is flush, green with yellow ripples here): a green disc with a
    blue edge and a notch, a yellow glint; two carry a red flower"""
    s = sheet()
    for (wx, wy), u0, v0, flower in LILIES:
        cx, cy = s.tile(wx + u0 - 0.5, wy + v0 - 0.5, Z)     # (u0, v0) across the cell
        pad = {(x, y) for (x, y) in ellipse(cx, cy, 6.5, 3.4) if not (x > cx + 1 and abs(y + 0.5 - cy) < 1.0)}
        for (x, y) in pad:
            s.put(x, y, Y if (x, y) == (int(cx) - 3, int(cy) - 1) else G)
        s.outline(pad, K)
        if flower:
            s.pat((".M.", "MWM", ".M."), int(cx) - 2, int(cy) - 2)
    return s


# ---- 6. the GARDEN GATE on the gazebo's steps (SPEC.md 141.41.12) -----------------------------------------
GATES = {}               # STRUCK for the bytes (ART.md): {"gate": "hedge_gate"} puts the wrought-iron gate back
_RING = (".#####.", "#######", "##...##", "##...##", "##...##", "#######", ".#####.")   # (keep/art.py's)


def gate():
    """1 cell: a WROUGHT-IRON garden gate - two leaves of blue bars, a yellow top rail with spear tips and a yellow
    scroll at its middle, between two red stone piers with yellow ball finials - and over it the RING (the key's
    channel) on a plaque, KEEP's language.  The grille's gaps are left OPEN (the guide's note): the leaves SLIDE
    apart into the piers, so frame 3 is the open gap; the plaque and the piers stay"""
    leaf = {}
    for u in range(0, 16):
        for v in range(0, 13):
            if v in (0, 1) or v == 9 or u in (0, 15) or u in (7, 8):
                leaf[(u, v)] = K if v != 9 else Y          # the frame, blue; the top rail yellow
            elif u % 2 == 1 and v < 9:
                leaf[(u, v)] = K                           # the bars
            elif u % 2 == 1 and v in (10, 11):
                leaf[(u, v)] = Y                           # the spear tips
            elif v == 5 and u in (3, 4, 11, 12):
                leaf[(u, v)] = Y                           # a scroll on each leaf
    posts = {}
    for u in (-3, -2, -1, 16, 17, 18):
        for v in range(0, 15):
            posts[(u, v)] = K if u in (-3, 18) else (Y if u in (-2, 16) else R)
        for v in (15, 16, 17):                             # the piers' ball finials
            if u in (-2, -1, 16, 17) or v == 16:
                posts[(u, v)] = Y if v < 17 else K
    flat = {}
    for dy in range(-5, 6):                                # the plaque: the channel's glyph large and upright
        for dx in range(-5, 6):
            if abs(dx) == 5 and abs(dy) == 5:
                continue
            flat[((8, 21), dx, dy)] = K if max(abs(dx), abs(dy)) == 5 else Y
    for j, row in enumerate(_RING):
        for i, ch in enumerate(row):
            if ch == "#":
                flat[((8, 21), i - 3, j - 3)] = K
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
                      "HEDGEHOP GARDENS' GATE (docs/plans/bonanza-courses/hedge/art.py writes this file): a wrought-iron\n"
                      "garden gate on the gazebo's steps between two stone piers, the RING on a plaque over it; the\n"
                      "leaves slide apart into the piers (SPEC.md 141.41.12) - drawn for `along x`; frame 0 shut, 3\n"
                      "open.")


# ---- the pieces -> their files and `art` lines ------------------------------------------------------------------
# The course's binding number is its ONE part's 8-byte identity form WITH the song (SPEC.md 141.30.4.1): 64,233 of
# 65,024 before the art, so the art had 791 bytes in all (ART.md).  PIECES is what fits; STRUCK the rest, each
# drawn, priced and kept here for the owner to put back once occluder cleanup frees bytes.
STRUCK = (("hedge_topiary", topiary_lower, None, "HEDGEHOP GARDENS: clipped yew finials on the lower garden's piers "
                                                 "(hedge/art.py)"),
          ("hedge_gazebo", topiary_gazebo, None, "HEDGEHOP GARDENS: the topiary behind the gazebo (hedge/art.py)"),
          ("hedge_roses", roses, None, "HEDGEHOP GARDENS: roses climbing the rose walk's pillars (hedge/art.py)"))
PIECES = (("hedge_jump", jump_arrow, None, "HEDGEHOP GARDENS: the JUMP's arrow, up the screen over the tall hedge "
                                           "(hedge/art.py)"),
          ("hedge_haha", haha, None, "HEDGEHOP GARDENS: chevrons, a running Hop over the ha-ha (hedge/art.py)"),
          ("hedge_lilies", lilies, None, "HEDGEHOP GARDENS: lily pads on the pond (hedge/art.py)"))


def pieces():
    return [(name, fn(), on, comment) for name, fn, on, comment in PIECES]


def lines():
    if GATES:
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
    text = open(os.path.join(A.COURSES, "hedge.bbc")).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: hedge.bbc does not carry `%s` (re-run sketch.py --bbc --force)" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _on, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(os.path.join(A.COURSES, "hedge.bbc"))
    forms = {r: B.one_part_len(c.model, r) for r in (4, 8)}      # SPEC.md 141.30.4.1: both forms must fit one part
    sh = c.sstored or [c.stored]
    print("art.py: ONE part %d bytes in RAM (of 65,024; the play compile, no song); its 8-byte identity form %d "
          "(%d to spare); %d blocks; %d occluder masks of 256, %d records; LZ4 %d (the 90 s class 18,825)"
          % (len(c.cga), forms.get(8, 0), 65024 - forms.get(8, 0), len(c.blocks), len(c.masks), len(c.records),
             sum(B.packed_len(x, "lz4") for x in sh)))
    return c


def price(out, only=None):
    """the course compiled with no art (the gate `style` the tool's default, as before the art step), with each piece
    alone and with every piece: blocks, masks, records, the part, its 8-byte identity form and LZ4 (the play compile,
    no song), two compiles at a time"""
    from multiprocessing import Pool
    text = open(os.path.join(A.COURSES, "hedge.bbc")).read()
    names = [n for n, _f, _o, _c in PIECES] + (["hedge_gate"] if GATES else [])
    jobs = [("none", ())] + [(n, (n,)) for n in names] + [("all", tuple(names))]
    if only:                                           # (a shared machine: the rows asked for alone)
        jobs = [j for j in jobs if j[0] in only]
    os.makedirs(out, exist_ok=True)
    args = []
    for tag, keep in jobs:
        t = "\n".join(ln for ln in text.split("\n")
                      if not (ln.startswith("art hedge_") and ln.split()[1][:-4] not in keep))
        if "hedge_gate" not in keep:
            t = t.replace(" art hedge_gate", "")
        path = os.path.join(out, "hedge-%s.bbc" % tag)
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


def camera():
    """each piece's seconds WHOLLY and PARTLY (a quarter or more) in the window on the route demo's run, both cards
    (KITE's camera.py, read for the world form: the course's origin and Y0 added to the sheet's pixels)"""
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    import bbcourse as B
    c = B.compile_course(os.path.join(A.COURSES, "hedge.bbc"))
    arts = []
    for name, s, _on, _c in pieces():
        arts.append((name, [(x + c.x0, y + c.y0) for (x, y) in s.pix]))
    runs = B.guide_runs(c)
    print("%-14s %-9s %7s %7s %7s" % ("piece", "card", "run s", "whole s", "part s"))
    for herc in (0, 1):
        Wd, _H, rl, _l = B.CARDS[herc]
        _name, r = runs[herc][0]
        hz = B.CARD_HZ[herc]
        for an, pix in arts:
            whole = part = 0
            for f in r.rows:
                xa, ya = 8 * f["c0"], f["R0"] * rl
                n = sum(1 for (x, y) in pix if xa <= x < xa + 8 * Wd and ya <= y < ya + B.WIN_LINES)
                if n == len(pix):
                    whole += 1
                elif n * 4 >= len(pix):
                    part += 1
            print("%-14s %-9s %7.1f %7.1f %7.1f" % (an, "Hercules" if herc else "CGA", len(r.rows) / hz,
                                                    whole / hz, part / hz))


BOXES = (((16, 29, 3), 64, 40, 0), ((15, 19.5, 3), 72, 48, 0), ((17, 36, 3), 88, 56, 0))


if __name__ == "__main__":
    arts = lines()
    if "--price" in sys.argv:
        i = sys.argv.index("--price")
        price(sys.argv[i + 1], sys.argv[i + 2].split(",") if len(sys.argv) > i + 2 and
              not sys.argv[i + 2].startswith("--") else None)
        sys.exit(0)
    if "--camera" in sys.argv:
        camera()
        sys.exit(0)
    for ln in arts:
        print(ln)
    if "--check" in sys.argv or "--png" in sys.argv:
        c = check(arts)
        print("art.py: hedge compiles at X0 %d, Y0 %d; every piece placed, none on the play's places" % (c.x0, c.y0))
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
            for ((wx, wy, z), w, h, dy) in BOXES:
                cx, cy = 16 * (wx - wy) + c.x0, 8 * (wx + wy) + 8 - 8 * z + c.y0 + dy
                boxes.append((int(cx - w // 2), int(cy - h // 2), w, h))
            print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=0))
            print(A.picture_png(c, out, pal=0))
