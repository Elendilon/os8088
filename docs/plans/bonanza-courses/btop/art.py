#!/usr/bin/env python3
"""THE BIG TOP's art (BTOP.md section 17; ART.md beside this file is the write-up, CLOCKS.md the clocks).  Host
only; nothing in `make` runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE, and the `.bba` files
it writes (apps/bonanza/courses/btop_*.bba) are committed.  sketch.py imports lines(), so a re-emitted course
keeps them.

    python3 docs/plans/bonanza-courses/btop/art.py              write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/btop/art.py --check      ...and compile the course: every line is in it,
                                                                no piece covers a place the play needs, and the
                                                                sizes with the clocks as the course names them AND
                                                                with the clock study's pick (clocks/frames.py's
                                                                `drum`) installed in this process
        [--log DEMO ...]                                        ...and the guide's run checks and the visibility
                                                                audit on each log, both ways
    python3 docs/plans/bonanza-courses/btop/art.py --png OUT    ...and OUT/picture-cga.png, picture-herc.png and
                                                                OUT/art-pieces.png (each piece, both cards)
    python3 docs/plans/bonanza-courses/btop/art.py --price DIR  what each piece costs alone (scratch in DIR)

Take every number with BB_CACHE=0 (set here): the compile cache keys neither .bba files nor scratch frames.

Every line is in the WORLD form (SPEC.md 141.58.89): pixels of the course's own projection, a cell's corner (a, b)
at height z at (16 (a - b), 8 (a + b) - 8 z), so the pieces stay put whatever `origin` does.  The inks are the
course's, by index: `palette 2 ground 1`, so 0 is the tent's dark BLUE on the CGA (black on the Hercules), 1 light
cyan, 2 light RED, 3 white; on the Hercules 1 and 2 are one grey checker, so every form is carried by white and
black as well.

The pieces are PAINT (SPEC.md 141.23.2): no mask, no record, a block of picture for each 8 x 8 they change.  None
lies on a prop's tile (the pads, the blower, the membrane, the bumpers and the cup draw themselves)."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402  (M is this palette's RED)

A.PALS[2] = ((0, 0, 170), (85, 255, 255), (255, 85, 85), (255, 255, 255))   # palette 2, bright, ground 1 (blue)
PAL = 2

# the places the play needs (btop.bbc): the pads, the flags, the clocks' tiles, the blower, the cup and the
# bumpers, with the floor height each stands on - --check refuses a piece on one
KEEP_CLEAR = [((8, 7), 7), ((15, 8), 7), ((15, 21), 5), ((16, 7), 7), ((33, 18), 4), ((16, 24), 5), ((17, 36), 5),
              ((25, 36), 5), ((31, 6), 7), ((8, 6), 7), ((8, 9), 7), ((26, 27), 8), ((25, 26), 8), ((27, 26), 8),
              ((25, 28), 8), ((27, 28), 8), ((22, 26), 10)]


def sheet():
    return A.Sheet(0, 0)


def proj(a, b, z):
    return 16 * (a - b), 8 * (a + b) - 8 * z


# ---- 1. the WIRES' BALLS: which ball walks which wire, painted at each wire's mouth on the high platform -------
# The tightrope is the course's whole language (BTOP.md section 9): the HIGH WIRE (x 8) is steel's, the LOW WIRE
# (x 11) rubber's, the NET (x 15) glass's - and the net's mouth is the glass pad itself, which draws the ball it
# makes.  So two discs on the platform's front row: a STEEL ball (dark, lit cyan, a white glint) before the
# high wire, beside the steel pad, and a RUBBER ball (red, a white band) before the low wire.  A disc on the floor,
# not a standing sign: a ball rolls over these tiles.
def disc(kind):
    def fn(u, v):
        du, dv = u - 0.5, v - 0.5
        r2 = (du * du + dv * dv) / 0.44 ** 2
        if r2 > 1.0:
            return None
        if r2 > 0.8:
            return K                                  # the edge
        lit = du + dv                                 # the light from the upper left (u and v small)
        if kind == "steel":                           # a DARK ball: black on the floor's white and cyan, lit cyan
            if -0.36 < lit < -0.2 and abs(du - dv) < 0.12:
                return W                              # the glint
            if lit < -0.12 and r2 < 0.6:
                return C if (int(u * 40) + int(v * 20)) & 1 or lit < -0.2 else K
            return K
        if abs(lit) < 0.07:
            return W                                  # rubber: a white band round the red
        if -0.36 < lit < -0.24 and abs(du - dv) < 0.1:
            return W                                  # its glint
        return M
    return fn


DISCS = (("btop_steel", (8, 8), 7, "steel", "the HIGH WIRE's mouth: a STEEL ball - steel walks it"),
         ("btop_rubber", (11, 8), 7, "rubber", "the LOW WIRE's mouth: a RUBBER ball - rubber hops it"))


# ---- 2. BUNTING round the CENTRE RING: white pennants under the drum's top edge ---------------------------------
RING = (24, 25, 29, 30, 8)                # the drum's cells (x0, y0, x1, y1) and its top (sketch.py's centre ring)
PEN = 1.0                                 # a pennant's width along the face, cells
DROP = 1.6                                # its depth at the point, units


def pennant(s_, z, ztop):
    """the pennant at fraction s_ (0 - 1 across it), z units: its ink or None"""
    d = ztop - z
    h = DROP * (1.0 - abs(2.0 * s_ - 1.0))           # the triangle's depth there
    if d < 0.12:
        return W                                      # the cord along the top edge
    if d <= h:
        return K if (h - d < 0.14 or s_ < 0.07 or s_ > 0.93) else W
    return None


def bunting(s):
    """pennants along the drum's two visible faces: the +y face (screen left, b = y1) and the +x (a = x1).  Every
    other pennant is white (the cyan of a real string would vanish into the red's grey on the Hercules)"""
    x0, y0, x1, y1, zt = RING
    for side in ("y", "x"):
        n = (x1 - x0) if side == "y" else (y1 - y0)
        if side == "y":
            xa, xb = proj(x0, y1, zt)[0], proj(x1, y1, zt)[0]
        else:
            xa, xb = proj(x1, y1, zt)[0], proj(x1, y0, zt)[0]
        for x in range(int(min(xa, xb)), int(max(xa, xb))):
            if side == "y":
                a, b = (x + 0.5) / 16.0 + y1, y1
                t = a - x0
            else:
                a, b = x1, x1 - (x + 0.5) / 16.0
                t = (y1 - b)
            if not 0.0 < t < n:
                continue
            k = int(t / PEN)
            ytop = 8 * (a + b) - 8 * zt
            for y in range(int(ytop) - 1, int(ytop) + 16):
                z = (8.0 * (a + b) - (y + 0.5)) / 8.0
                if z >= zt or z < zt - DROP - 0.1:
                    continue
                if side == "x" and 2.0 <= t < 3.0:
                    continue                          # (the plank into the ring abuts the face there)
                ink = pennant((t - k * PEN) / PEN, z, zt)
                if k & 1 and ink == W and zt - z >= 0.12:
                    continue                          # every other pennant RED: the face's own, outlined
                if ink is not None:
                    s.put(x, y, ink)


# ---- the pieces -> their files and `art` lines ---------------------------------------------------------------------
def pieces():
    out = []
    for name, (wx, wy), z, kind, what in DISCS:
        s = sheet()
        s.floor(wx, wy, z, disc(kind), margin=0.0)
        out.append((name, s, "THE BIG TOP: %s (btop/art.py)" % what))
    s = sheet()
    bunting(s)
    out.append(("btop_bunting", s, "THE BIG TOP: bunting under the centre ring's top edge (btop/art.py)"))
    return out


def lines():
    return [s.write(name, comment) + " world" for name, s, comment in pieces()]


def tile_px(wx, wy, z):
    cx, cy = 16 * (wx - wy), int(round(8 * (wx + wy) + 8 - 8 * z))
    return {(x, y) for y in range(cy - 9, cy + 9) for x in range(cx - 17, cx + 17)
            if abs(x + 0.5 - cx) / 17.0 + abs(y + 0.5 - cy) / 9.0 <= 1.0}


def sizes(B, c):
    sh = c.sstored or [c.stored]
    return {"part": len(c.cga), "blocks": len(c.blocks), "masks": len(c.masks), "records": len(c.records),
            "lz4": sum(B.packed_len(x, "lz4") for x in sh), "lzb": sum(B.packed_len(x, "lzb") for x in sh)}


def _B():
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    os.environ["BB_CACHE"] = "0"
    import bbcourse as B
    return B


def with_frames(B, text):
    """the course text with the clock study's pick named on its four clocks, installed in THIS process only"""
    sys.path.insert(0, os.path.join(HERE, "clocks"))
    import clockkit
    import frames as F
    clockkit.install(B, F)
    names = iter(n for n, _e in F.CONCEPTS["drum"])
    return re.sub(r"^clock (\d+) (\d+)( frame \w+)?", lambda m: "clock %s %s frame %s" % (
        m.group(1), m.group(2), next(names)), text, flags=re.M)


def check(arts, frames=False):
    path = os.path.join(A.COURSES, "btop.bbc")
    text = open(path).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: btop.bbc does not carry `%s`" % ln)
    clear = set()
    for (cell, z) in KEEP_CLEAR:
        clear |= tile_px(cell[0], cell[1], z)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a place the play needs" % (name, len(hit)))
    B = _B()
    if frames:
        text = with_frames(B, text)
    c = B.compile_course(text, fname=path)
    return B, c, sizes(B, c)


def price(d):
    """each piece alone, all, and none: the course text with `art` lines struck (scratch files in D)"""
    B = _B()
    path = os.path.join(A.COURSES, "btop.bbc")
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
        print("%-18s blocks %4d (%+d)  part %6d (%+d)  masks %3d (%+d)  LZ4 %6d (%+d)" % (
            label, z["blocks"], z["blocks"] - base["blocks"], z["part"], z["part"] - base["part"], z["masks"],
            z["masks"] - base["masks"], z["lz4"], z["lz4"] - base["lz4"]))


BOXES = (("the wires' mouths", 10, 9, 7, 160, 96), ("the centre ring", 27, 29, 7, 200, 128))


if __name__ == "__main__":
    arts = lines()
    for ln in arts:
        print(ln)
    if "--price" in sys.argv:
        price(sys.argv[sys.argv.index("--price") + 1])
    if "--check" in sys.argv or "--png" in sys.argv:
        logs = [sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == "--log"]
        for fr in (False, True):
            B, c, d = check(arts, fr)
            print("art.py: %s: part %d, blocks %d, masks %d, records %d, LZ4 %d, LZB %d (without the song)" % (
                "the clock study's pick (drum) installed" if fr else "the course as named", d["part"], d["blocks"],
                d["masks"], d["records"], d["lz4"], d["lzb"]))
            if logs:
                print("    " + c.guide_static)
                runs = [(os.path.basename(lg), open(lg, "rb").read()) for lg in logs]
                for ln in B.guide_run_checks(c, runs):
                    print("    " + ln)
                for nm, demo in runs:
                    print("    %s: %s" % (nm, B.visibility(c, demo=demo)[0][0]))
            if "--png" in sys.argv and fr:
                out = sys.argv[sys.argv.index("--png") + 1]
                boxes = []
                for (_cap, wx, wy, z, w, h) in BOXES:
                    cx, cy = 16 * (wx - wy) + c.x0, 8 * (wx + wy) - 8 * z + c.y0
                    boxes.append((int(cx - w // 2), int(cy - h // 2), w, h))
                print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=PAL))
                print(A.picture_png(c, out, pal=PAL))
