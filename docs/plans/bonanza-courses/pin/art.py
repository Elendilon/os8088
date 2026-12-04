#!/usr/bin/env python3
"""PINBALL PALACE's art (PIN.md section 17; ART.md beside this file is the write-up).  Host only; nothing in `make`
runs it.  ../artkit.py is the kit; this file is the artwork's SOURCE, and the `.bba` files it writes
(apps/bonanza/courses/pin_*.bba) are committed.  sketch.py imports lines(), so a re-emitted course keeps them.

    python3 docs/plans/bonanza-courses/pin/art.py              write the .bba files, print the `art` lines
    python3 docs/plans/bonanza-courses/pin/art.py --check      ...and compile the course (BB_CACHE=0): every line
                                                               is in it, no piece covers a tile a prop, a flag,
                                                               the start, the cup or a clock draws, and the sizes
                                                               (part, RECB 8 form, masks, blocks, LZ4)
    python3 docs/plans/bonanza-courses/pin/art.py --price      each piece alone against no art (a compile each)
    python3 docs/plans/bonanza-courses/pin/art.py --png OUT    ...and OUT/picture-cga.png, picture-herc.png and
                                                               OUT/art-pieces.png (each piece, both cards)

Every line is in the WORLD form (SPEC.md 141.58.89, as vault/art.py's and regat/art.py's): X Y are pixels of the
course's own projection, a cell's corner (a, b) at height z at (16 (a - b), 8 (a + b) - 8 z), so the pieces stay
put whatever the picture's origin does.  The table is laid square to the screen (`box`), so in this projection a
point (a, s) of the sketch's screen grid, s in the ENGINE's rows, is at x = 16 a, y = 8 s - 8 z, and a box's
front edge is a flat rectangle facing the player: the backglass's is where the sign hangs.

The inks are palette 1 (ink 0 black, 1 cyan, 2 magenta, 3 white); on the Hercules 1 and 2 are one grey checker,
so every form is drawn in 0 and 3 as well.  All the pieces are PAINT (SPEC.md 141.23.2): no mask, no record, a
block of picture for each 8 x 8 they change.  None lies on a tile a prop draws."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import artkit as A                                     # noqa: E402
from artkit import K, C, M, W                          # noqa: E402

SO = 20                                                # the sketch's s = 0 is the engine's s = SO (sketch.py)
COURSE = os.path.join(A.COURSES, "pin.bbc")


def cell(a, s):
    """sketch.py's C(): the cell whose TOP corner is at the sketch's screen point (a, s)"""
    return (s + SO + a) // 2, (s + SO - a) // 2


def sheet():
    return A.Sheet(0, 0)


def down(fn):
    """a floor paint turned to point DOWN the screen (the tile's near corner)"""
    return lambda u, v: fn(1.0 - u, 1.0 - v)


# ---- 1. the JACKPOT sign on the backglass's face ----------------------------------------------------------------
# the backglass (`wall box -13 13 23 27 flat 14.5`) stands on the gallery's back edge; its front is the flat
# rectangle x -208 .. 208, y 8 * 27 - 8 * 14.5 = 100 down to the gallery's floor (7.5) at y 156 (the marquee that
# stood on it went in the size pass: this sign is the head now).  The sign is a lit panel - "JACKPOT" in white
# on a black plate in a white frame - centred over the cup (a = 0), high enough that the gallery's bumpers
# (12, 16) and (16, 12) never stand in front of it and the cup's pin stays under it.
SIGN_Y = 140    # the plate's top line: LOW on the face, so the window has it while the ball waits on the band for
#                 the drop targets (at 104 the route demo had it whole for 0.6 s: MEASURED, `--camera`), and on
#                 the picture's block rows (Y0 -36), so the plate is 14 blocks and not 21

def jackpot(s):
    text = "JACKPOT"
    w = 6 * len(text) - 1
    x0, x1 = -(w // 2) - 4, (w - w // 2) + 3
    y0, y1 = SIGN_Y, SIGN_Y + 12
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            edge = x in (x0, x1) or y in (y0, y1)
            s.put(x, y, W if edge else K)
    s.text(text, 0, y0 + 3, W)


# ---- 2. the LOCK insert on the lock's landing ------------------------------------------------------------------
# the ramp's top (`floor box -11 -7 35 41 flat 6.5`); the lock is the teleport at (14, 22).  The insert is
# "LOCK" on a white lamp lens on the whole tile beside it, (13, 23), which no way crosses
LOCK_TILE, LOCK_Z = (13, 23), 6.5


def lock(s):
    cx, cy = s.tile(LOCK_TILE[0], LOCK_TILE[1], LOCK_Z)
    lens = {(x, y) for y in range(cy - 5, cy + 4) for x in range(cx - 14, cx + 14)
            if not (x in (cx - 14, cx + 13) and y in (cy - 5, cy + 3))}     # a lamp insert, its corners cut
    for (x, y) in lens:
        s.put(x, y, W)
    s.outline(lens, K)
    s.text("LOCK", cx, cy - 4, K)


# ---- 3. arrows on the floor: the plunger lane and the ramp (artkit's paints) -----------------------------------
# STRUCK in the size pass (each about 6 - 8 blocks, 75 LZ4): the boosts under them draw their own arrows, so the
# floor arrows said twice what the table already says.  ARROWS_ALL keeps them for the owner (ART.md)
ARROWS_ALL = (("pin_lane", cell(10, 36), 6.5, A.up_arrow, "the plunger lane: UP the table, past the boosts"),
          ("pin_ramp", cell(-10, 32), 5.5, A.up_arrow, "the ramp's middle flight: UP to the lock"))
ARROWS = tuple(x for x in ARROWS_ALL if os.environ.get("PIN_ARROWS") == "1")


def pieces():
    """(name, sheet, comment) a piece"""
    out = []
    s = sheet()
    jackpot(s)
    out.append(("pin_jackpot", s, "PINBALL PALACE: the JACKPOT sign on the marquee's face (pin/art.py)"))
    s = sheet()
    lock(s)
    out.append(("pin_lock", s, "PINBALL PALACE: the LOCK insert on the lock's landing (pin/art.py)"))
    for name, (wx, wy), z, fn, what in ARROWS:
        s = sheet()
        s.floor(wx, wy, z, fn)
        out.append((name, s, "PINBALL PALACE: %s (pin/art.py)" % what))
    return out


def lines(only=None):
    return [s.write(name, comment) + " world" for name, s, comment in pieces() if only is None or name in only]


def tile_px(wx, wy, z):
    """the projection's pixels of a tile's top diamond, its border included"""
    cx, cy = 16 * (wx - wy), int(round(8 * (wx + wy) + 8 - 8 * z))
    return {(x, y) for y in range(cy - 9, cy + 9) for x in range(cx - 17, cx + 17)
            if abs(x + 0.5 - cx) / 17.0 + abs(y + 0.5 - cy) / 9.0 <= 1.0}


def prop_tiles(text):
    """the tiles the play draws itself (props, teleports, pads, flags, the start, the cup, the clocks, the
    see-saws, the saucer's pit and its sand), read off the course file"""
    out = set()
    for ln in text.split("\n"):
        w = ln.split("#")[0].split()
        if not w:
            continue
        if w[0] in ("prop", "pad", "cup", "checkpoint", "start", "clock"):
            i = 2 if w[0] in ("prop", "pad") else 1
            out.add((int(w[i]), int(w[i + 1])))
        elif w[0] == "teleport":
            out |= {(int(w[2]), int(w[3])), (int(w[5]), int(w[6]))}
        elif w[0] == "tube":
            out |= {(int(w[2]), int(w[3])), (int(w[4]), int(w[5]))}
        elif w[0] == "seesaw" or (w[0] in ("pit", "surface") and "rect" in w):
            j = w.index("rect") + 1 if "rect" in w else 1
            x0, y0, x1, y1 = map(int, w[j:j + 4])
            out |= {(x, y) for x in range(x0, x1) for y in range(y0, y1)}
    return out


def heights(text):
    """{cell: its floor's top} for the tiles prop_tiles() names, from the sketch's model (good enough for the
    clear-place test: the art is checked against the tile's diamond at that height and one unit either side)"""
    sys.path.insert(0, HERE)
    import sketch
    return {k: max(v) for k, v in sketch.p.cells.items()}


SONG_LZ4 = 1024             # ...and its LZ4 alone (tools/bbmusic.py emit, packed_len): added to a no-song compile
SONG_STORED = 2004          # section S, pinball.bmu's 1,994 bytes as the part stores them (the play compile has no song)


def sizes(B, c):
    """the play compile's sizes; "one8" is the binding figure, the 8-byte identity form PLUS the song (SPEC.md
    141.30.4.1: under 65,024 or the course is two parts)"""
    sh = c.sstored or [c.stored]
    song = 0 if c.model.get("song") else SONG_STORED
    return {"part": len(c.cga) + song, "one8": B.one_part_len(c.model, 8) + song, "blocks": len(c.blocks),
            "masks": len(c.masks), "records": len(c.records),
            "lz4": sum(B.packed_len(x, "lz4") for x in sh) + (0 if song == 0 else SONG_LZ4)}


def compile_text(text):
    sys.path.insert(0, os.path.join(A.ROOT, "tools"))
    os.environ["BB_CACHE"] = "0"                       # (the compile cache keys neither .bba nor scratch frames)
    import bbcourse as B
    return B, B.compile_course(text, fname=COURSE)


def check(arts):
    """the course carries every line, no piece covers a tile the play draws; -> (B, the compile, its sizes)"""
    text = open(COURSE).read()
    for ln in arts:
        if not re.search(r"^%s\s*$" % re.escape(ln), text, re.M):
            sys.exit("art.py: pin.bbc does not carry `%s`" % ln)
    zs = heights(text)
    clear = set()
    for k in prop_tiles(text):
        z = zs.get(k, 6)
        for dz in (-1, 0, 1):
            clear |= tile_px(k[0], k[1], z + dz)
    for name, s, _c in pieces():
        hit = clear & set(s.pix)
        if hit:
            sys.exit("art.py: %s covers %d pixels of a tile the play draws" % (name, len(hit)))
    B, c = compile_text(text)
    return B, c, sizes(B, c)


def price():
    """each piece ALONE on the course without art (a compile each) - the per-piece table of ART.md"""
    text = open(COURSE).read()
    bare = "\n".join(ln for ln in text.split("\n") if not ln.startswith("art pin_"))
    B, c = compile_text(bare)
    d0 = sizes(B, c)
    print("no art: %s" % d0)
    for name, s, _c in pieces():
        ln = s.write(name, _c) + " world"
        B, c = compile_text(bare + "\n" + ln + "\n")
        d = sizes(B, c)
        print("%-12s blocks %+d one8 %+d masks %+d LZ4 %+d" % (name, d["blocks"] - d0["blocks"],
                                                              d["one8"] - d0["one8"], d["masks"] - d0["masks"],
                                                              d["lz4"] - d0["lz4"]))


def camera(B, c, logs):
    """what the CAMERA shows of each piece on the route demo (kite/camera.py's method: bbcourse.guide_runs, the run
    --guide reads, the window once a frame): seconds WHOLLY in the window and partly (a quarter or more)"""
    runs = B.guide_runs(c, logs[:1])                  # the route demo's recorded run (the first --log)
    for name, s, _c in pieces():
        pix = [(x + c.x0, y + c.y0) for (x, y) in s.pix]
        out = []
        for herc in (0, 1):
            W_, _H, rl, _l = B.CARDS[herc]
            _n, r = runs[herc][0]
            whole = part = 0
            for f in r.rows:
                xa, ya = 8 * f["c0"], f["R0"] * rl
                n = sum(1 for (x, y) in pix if xa <= x < xa + 8 * W_ and ya <= y < ya + B.WIN_LINES)
                whole += n == len(pix)
                part += len(pix) > n * 1 and n * 4 >= len(pix)
            out.append("%s %.1f s whole, %.1f s partly" % ("Hercules" if herc else "CGA", whole / B.CARD_HZ[herc],
                                                          part / B.CARD_HZ[herc]))
        print("camera: %-12s %s" % (name, "; ".join(out)))


BOXES = (("the backglass", 0, 150, 224, 96), ("the lock", 16 * (13 - 23), 8 * 36 - 52, 96, 64))


if __name__ == "__main__":
    arts = lines()
    for ln in arts:
        print(ln)
    if "--price" in sys.argv:
        price()
    if "--check" in sys.argv or "--png" in sys.argv:
        B, c, d = check(arts)
        print("art.py: part %d with the song, its 8-byte identity form with the song %d (%d under 65,024), blocks %d, masks %d, records %d, LZ4 %d" % (
            d["part"], d["one8"], 65024 - d["one8"], d["blocks"], d["masks"], d["records"], d["lz4"]))
        if "--log" in sys.argv:                        # the guide's run checks and the visibility audit, in THIS
            for i, a_ in enumerate(sys.argv):          # process (regat/art.py's way), one log at a time
                if a_ == "--log":
                    lg = sys.argv[i + 1]
                    demo = open(lg, "rb").read()
                    print("%s:" % os.path.basename(lg))
                    for ln in B.guide_run_checks(c, [(os.path.basename(lg), demo)]):
                        print("    " + ln)
                    print("    " + B.visibility(c, demo=demo)[0][0])
                    if "--dither" in sys.argv:          # THE DITHER MAP on this run (the whole-list camcheck's
                        for herc in (False, True):      # item, on this course's own runs: spine/measure.py's)
                            out = B.cam_dither(c, herc, log=demo)
                            print("    dither, %s: %s" % ("Hercules" if herc else "CGA", "; ".join(
                                "tap %d: %d samples, %d reverse" % (t, len(v), sum(1 for q in v if q[2] > q[3]))
                                for t, v in sorted(out.items()))))
        if "--camera" in sys.argv:
            camera(B, c, [(os.path.basename(a_), open(a_, "rb").read()) for i, a_ in enumerate(sys.argv)
                          if i and sys.argv[i - 1] == "--log"])
        if "--png" in sys.argv:
            out = sys.argv[sys.argv.index("--png") + 1]
            boxes = [(int(cx - w // 2 + c.x0), int(cy - h // 2 + c.y0), w, h) for (_n, cx, cy, w, h) in BOXES]
            print(A.crop_png(c, boxes, os.path.join(out, "art-pieces.png"), pal=1))
            print(A.picture_png(c, out, pal=1))
