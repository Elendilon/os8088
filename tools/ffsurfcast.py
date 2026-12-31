#!/usr/bin/env python3
"""EIGHT WAYS' CAST AND LOOSE THINGS ON THE VGA, for tools/ffsurf.py (docs/FLIPPER-SPEC.md 120.17, 120.18).

    python3 tools/ffsurfcast.py                 what each part takes, and what of it a flipper's place cuts

What there is of each and what it is called is surf/ocast.py's (POSES, GOES); the pictures are surf/out/eightways.json's sprites. Here is which sprites a pose is, how several of
that file's boxes that stand on the same addresses are ONE box of the writer's (tools/ffcast.py: an address is one box's), and the loose things as apps/flipper/ffloose.inc takes them.
apps/flipper/ffocv.inc has the other end of it: the table from ocast's poses to these (boxmap()).
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import fftable as F                                # noqa: E402
import ffcast as C                                 # noqa: E402

SPLATS = {"land": ("splat0", 0), "sit": ("splat1", 0), "run": ("splat2", 0), "drip": ("splat3", -3)}      # (and lines moved: none under line 245, where his face begins)
# WHAT STANDS IN ONE PLACE and is drawn whole, in one image (apps/flipper/ffloose.inc, a slot that keeps nothing): the pictures a box has, a sprite of eightways.json's or none. The first is
# what the plate has. (A clam that shuts is 959 addresses, and no cell holds her: what shuts is her inside)
BOXES = [("BOAT", ["wreckfin", "gold0", "gold1"]), ("MORAY", ["moray-out", "moray-in", "moray-hit", "moray-bare"]), ("CAR", [None, "car-open", "car-in"]),
         ("SPLAT", [None] + list(SPLATS.values())), ("CLAM", ["clam-open", "clam-pearl", "clam-lid"]),
         ("FOOT", ["boy-fin", None]), ("LAD", [None, "lad-hit", "lad-cheer", "lad-tug"]), ("LINE", [None, "line-fish"]), ("BILL", ["bill-fin", None, "bill-fish"]), ("PIT", [None, "blows"]),
         ("CRAB", [None, "crab-shut", "crab-wide"]), ("LID", ["moray-out", "moray-out-lid", "moray-in", "moray-in-lid"]), ("JAW", ["moray-out", "moray-out-jaw", "moray-bare", "moray-bare-jaw"])]
# ...and two that LIE OVER ANOTHER, the moray's: of two pictures of him, one after the other here, the addresses that differ and no more. 0 is as he was drawn, and nobody's picture
OVER = ("LID", "JAW")
BILLFIN = ("..KKKKK.......KKKKKK....", ".KYYYYYKKKKKKKLLLLLLKK..", "KYYYYYYYYKLLLLLBBBBBBBK.", "KYKKKYYYYKLBBBBBBBBBBBBK", "KYKKKKYYYKSSSSSSBBBBBBK.", "KYYYYYYYyKBBBBBBSSSSSSK.",
           ".KyyyyyyyKBBBBBBBBBBBBBK", "..KKKKyyyKSSSSBBBBBBBBK.", "......KKKKDDDDSSSSBBDK..", "..........KKKDDDDDSSSSK.", ".............KKKKDDDDDK.", ".................KKKKK..")


GOLD = ("       oo      ", "     oo.oo  o  ", "   oo.oooo.ooo ", "  o.ooo.oo.oo.o", " oo.oo.ooo.ooo.", "oo.ooo.oo.oo.oo", ".o.oo.ooo.oo.o.")


def near(pal, r, g, b):
    """The nearest of the 48 colours every look has (the page's own)."""
    return min(range(1, 48), key=lambda i: (int(pal[i][0]) - r) ** 2 + (int(pal[i][1]) - g) ** 2 + (int(pal[i][2]) - b) ** 2)


def gold(pal, k):
    """What was behind the duck, and a glint on it."""
    o, dot, w = near(pal, 255, 200, 60), near(pal, 190, 110, 30), near(pal, 255, 255, 255)
    px = bytes((w if (3 * i + 5 * j + 7 * k) % 23 == 0 else o if c == "o" else dot) if c != " " else 0 for j, r in enumerate(GOLD) for i, c in enumerate(r))
    return dict(x=254, y=586, w=15, h=7, raw=px)


def blows(pal):
    """THE WHALE BLOWS: foam that boils in his pit's mouth and sprays to both sides, 64 by 34. The column (tools/ffspout.py) stands in the middle of it from its line SP_MOUTHY up, and is behind what
    stands beside it. It is that water: white, and two of the column's three entries (the third is HOLE's
    number), which run outwards here."""
    import numpy as np
    import ffspout as SP
    foam = near(pal, 255, 255, 255)
    cx, y0, h = SP.MOUTHX, SP.MOUTHY - 12, 34
    a, runs = np.zeros((h, 64), np.uint8), SP.ENTRIES[:2] + (foam,)
    assert HOLE not in runs
    # heads of bubbles: where from the mouth's middle and line, how large. White at the rim, and inside more and less of the water
    heads = ((0, 10, 15, 10.5), (-13, 5.5, 7, 8), (13, 6.5, 7, 8.5), (-20.5, 12, 7, 6), (20.5, 12, 7.5, 6.5), (-27, 15, 5, 3.5), (27.5, 14.5, 5, 4), (-8, 15, 9, 6), (9, 15, 9, 6))
    for y in range(h):
        for x in range(64):
            X, Y = x + .5 - 32, y + y0 + .5 - SP.MOUTHY
            q = min(((X - u) / r) ** 2 + ((Y - v) / t) ** 2 for u, v, r, t in heads)
            if q < 1:
                d, n = (X * X + (1.7 * (Y - 9)) ** 2) ** .5, (x * 7 + y * 11 + x * y % 5) % 9
                a[y, x] = foam if q > .7 and Y < 16 or n < 2 else runs[-(int(d + n % 3) // 3) % 3]
    for s in (-1, 1):                                               # the spray: three arcs a side, in drops
        for w, top, n, k0 in ((9, 13, 5, 0), (16, 11, 6, 1), (21, 6, 6, 2)):
            for k in range(n):
                u = (k + .6) / n
                x, y = int(32 + s * (9.5 + w * u)), int(SP.MOUTHY + 4 - top * 4 * u * (1 - u) * .97 + 9 * u * u - y0)
                for dx, dy in ((0, 0), (0, 1), (s, 1)) if (k + k0) % 2 else ((0, 0), (0, 1)):
                    if 0 <= x + dx < 64 and 0 <= y + dy < h and not a[y + dy, x + dx]:
                        a[y + dy, x + dx] = foam if (k + dy) % 3 else runs[(k + k0) % 3]
    c = 32 - SP.WIDE // 2
    a[:SP.MOUTHY - y0, c:c + SP.WIDE] = 0                          # (where the column stands is the column's)
    return dict(x=cx - 32, y=y0, w=64, h=h, raw=a.tobytes())


def held(sprites):
    """What the friends have by them: the pelican's fin across his bill, the fish that fed him there, and the boy's on his line."""
    import numpy as np
    import base64
    ink = dict(K=1, Y=18, y=17, L=32, B=30, S=36, D=29)            # (the fin's own colours: eightways.json's pelfin)
    fish = sprites["snack-pel"]
    up = np.rot90(np.frombuffer(base64.b64decode(fish["px"]), np.uint8).reshape(fish["h"], fish["w"]), -1)
    return {"bill-fin": dict(x=56, y=171, w=24, h=12, raw=bytes(ink.get(c, 0) for r in BILLFIN for c in r)), "bill-fish": dict(fish, x=56, y=166),
            "line-fish": dict(x=198, y=163, w=up.shape[1], h=up.shape[0], raw=up.tobytes())}


def lid(bare, sprites):
    """The clam shut, as much of her as opens: what is inside her rim is her shut shell's, in a box of 64 by 46."""
    import numpy as np
    import base64
    (o, a), (s, b) = ((v, np.frombuffer(base64.b64decode(v["px"]), np.uint8).reshape(v["h"], v["w"])) for v in (sprites["clam-open"], sprites["clam-shut"]))
    a = a.copy()
    x0, y0, x1, y1 = LID
    to, by = a[y0 - o["y"]:y1 - o["y"], x0 - o["x"]:x1 - o["x"]], b[y0 - s["y"]:y1 - s["y"], x0 - s["x"]:x1 - s["x"]]
    y, x = np.mgrid[y0:y1, x0:x1]
    dome = ((x + .5 - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2 + ((y - 560) / 29.0) ** 2 <= 1
    dome |= y >= 560                                                # (round over her lip, and down to it at both sides)
    edge = dome & (y < 566) & ~(np.roll(dome, 1, 0) & np.pad(dome, 1)[1:-1, 2:] & np.pad(dome, 1)[1:-1, :-2])
    to[dome & (by != 0)] = by[dome & (by != 0)]
    to[edge] = 1
    return dict(o, raw=a.tobytes())


LID = (28, 532, 92, 578)


def boxes(bare, sprites, pal, used):
    """-> [(name, x, y, [a picture, HOLE where the plate is let be])]: of each box the addresses that any two of its pictures have another, whole; none that a flipper or a display writes."""
    import numpy as np
    import base64
    extra = {"gold0": gold(pal, 0), "gold1": gold(pal, 1), "clam-lid": lid(bare, sprites), "blows": blows(pal), **held(sprites)}
    out = []

    def lay(pic, q):
        n, dy = q if isinstance(q, tuple) else (q, 0)
        s = extra.get(n) or sprites[n]
        px = np.frombuffer(s.get("raw") or base64.b64decode(s["px"]), np.uint8).reshape(s["h"], s["w"])
        win = pic[s["y"] + dy:s["y"] + dy + s["h"], s["x"]:s["x"] + s["w"]]
        win[px[:, :win.shape[1]] != 0] = px[:, :win.shape[1]][px[:, :win.shape[1]] != 0]
    order = ["CLAM", "MORAY", "BOAT", "BILL", "LAD", "LINE", "PIT", "CAR", "SPLAT", "FOOT", "CRAB"]               # (as ffsurf.py CAST paints them on the plate: where two meet by a pixel each has the other as a game begins)
    flippers = used
    for name, poses in BOXES:
        pics = []
        for q in poses:
            pic = bare.copy()
            for n in order:
                z = q if n == name or name in OVER and n == "MORAY" else dict(BOXES)[n][0]
                if z:
                    lay(pic, z)
            mid = pic[200:424]                                      # (between the ends no colour is an end's: a view of the other end has it another)
            for e in [e for e in np.unique(mid) if 48 <= e < 64 or e >= 192]:
                mid[mid == e] = near(pal, *(int(v) for v in pal[e]))
            pics.append(pic)
        t = np.stack(pics)
        if name in OVER:
            m = [np.repeat((t[k & ~1] != t[k | 1]).reshape(-1, 80, 4).any(2) & ~flippers, 4, 1) for k in range(len(t))]
            ys, xs = np.nonzero(np.any(m, 0))
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min() // 4 * 4, xs.max() // 4 * 4 + 4
            out.append((name, int(x0), int(y0), [np.where(a, q, HOLE).astype(np.uint8)[y0:y1, x0:x1] for a, q in zip(m, t)], 0))
            continue
        any_ = (t != t[0]).any(0).reshape(-1, 80, 4).any(2)
        cut, any_ = int((any_ & used).sum()), any_ & ~used
        used = used | any_                                          # (nor one that another of them does)
        ys, xs = np.nonzero(any_)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        whole = np.repeat(any_, 4, 1)
        out.append((name, 4 * int(x0), int(y0), [np.where(whole, q, HOLE).astype(np.uint8)[y0:y1, 4 * x0:4 * x1] for q in pics], cut))
    return out


# --------------------------------------------------------------------------
# the loose things
# --------------------------------------------------------------------------
# A slot's pictures stand together, in ocast.GOES' order: the shoal's, and the half of it that is out of the rocks; what goes with the ball, and the feathers of a gull that was hit; his head under the
# board. Then the two that KEEP NOTHING under them (their place for the plate is 0): his mouth, in a cell of its own, and the boxes
FIRST = dict(DIVER=0, SHOAL=12, LEAD=16, BOTTLE=24, PUFF=26, FEATHER=34, PEEK=37, MOUTH=45, BOX=52)
NPIC = 52 + sum(len(v) for _, v in BOXES)
SLOTS = ("DIVER", "SHOAL", "BOTTLE", "PUFF", "PEEK", "MOUTH", "BOX")
SPAN = dict(DIVER=(0, 12), SHOAL=(12, 24), BOTTLE=(24, 26), PUFF=(26, 37), PEEK=(37, 45), MOUTH=(45, 52), BOX=(52, NPIC))
# ONE CELL FOR THE FIVE AND THE BOXES, for one of them is made in an image: (column, line, addresses, lines); and beside it a place each for the plate under it. All of
# it in the 64 addresses beside the compose buffer; what is left of those is the flippers' (strips())
CELL = (16, 0, 16, 46)
SAVE = dict(DIVER=(32, 0, 11, 21), SHOAL=(43, 0, 11, 25), PUFF=(54, 0, 12, 24), PEEK=(66, 0, 9, 33), BOTTLE=(16, 46, 7, 14), MOUTH=(32, 27, 14, 17))
TILE = (69, 33, 11, 9)                                           # ...and what the whale's column is copied from (tools/ffspout.py)
FRY = {7: (42, 6), 11: (4, 3)}                                   # the shoal's own entries, that nothing else is painted in: which of the art's colours each has the place of
HOLE = 255
_M = {}


def strips():
    """[(column, line, addresses)]: what the cells leave, line by line."""
    used = [bytearray(80) for _ in range(F.SIDE_H)]
    for c, r, w, h in [CELL, TILE] + list(SAVE.values()):
        assert 16 <= c and c + w <= 80 and r + h <= F.SIDE_H
        for j in range(r, r + h):
            assert not any(used[j][c:c + w]), "a cell lies over another's"
            used[j][c:c + w] = b"\1" * w
    out = []
    for r, row in enumerate(used):
        c = 16
        while c < 80:
            e = c
            while e < 80 and not row[e]:
                e += 1
            if e > c:
                out.append((c, r, e - c))
            c = max(e, c + 1)
    return out


CONE = ("..PPP..", ".PPPPP.", ".PPPPP.", "..CCC..", "..CCC..", "...C...")
DROP = (".W.", ".W.", "WWW", "WWW", "WWW")


FEATHERS = ("...W....W...|..WgW..WgW..|...W.WW.W...|.W..WggW..W.|WgW.WWWW.WgW|.W...WW...W.", "W....W.....W|.W..gW...Wg.|............|gW........Wg|W....W......|....Wg...W..",
            "W..........W|............|.....g......|............|g.........W.|.....W......")                # (trial/page.src.html's, two pixels a letter)


def pictures(sprites, pal, more=None):
    """Every loose picture: [(its parts [(pixels, its left edge)], from its left edge to its place, from its first line to it)], FIRST's order. A PART is drawn over the ones before it, and
    is one part of several pictures: a diver is his front half and his legs. more: (his mouth's pictures, boxes()), the first time."""
    import numpy as np
    import base64
    if "pics" in _M:
        return _M["pics"]
    mouths, stand = more

    def px(n):
        s = sprites[n]
        return np.where((p := np.frombuffer(base64.b64decode(s["px"]), np.uint8).reshape(s["h"], s["w"])) == 0, HOLE, p).astype(np.uint8), s

    def whole(p):
        return np.pad(p, ((0, 0), (0, -p.shape[1] % 4)), constant_values=HOLE)

    def over(a, b):
        """What b has that a has not; and b has all of a's but what this lies over."""
        d = np.where(a != b, b, HOLE)
        assert not ((a != b) & (b == HOLE)).any(), "a part would have to take something away"
        return d
    def fry(n):
        """The shoal, in two entries of its own (FRY): what is light, and what is not."""
        p, s = px("fry" + n)
        for a, b in FRY.items():
            for e in b:
                p[p == e] = a
        return p, s
    out = []
    # the diver: his front half, his legs, and what is behind them, with both his fins or with one; all on one ground, so that the same half is the same bytes
    for one in ("", "-one"):
        for n in ("l0", "l1", "r0", "r1", "hit-l", "hit-r"):
            p, s = px("swim-%s%s" % (n, one))
            x0, y0 = 143 if "l" in n else 133, 374
            q = np.full((21, 44), HOLE, np.uint8)
            q[s["y"] - y0:s["y"] - y0 + p.shape[0], s["x"] - x0:s["x"] - x0 + p.shape[1]] = p
            c = 24
            r = np.nonzero((q != HOLE).any(1))[0]
            q = q[r[0]:r[-1] + 1]
            out.append(([(q[:, :c], 0), (q[:, c:], c)], 160 - x0, 384 - y0 - int(r[0])))
    for n in ("l0", "l1", "r0", "r1"):
        p, s = fry(n)
        out.append(([(whole(p)[:, :20], 0), (whole(p)[:, 20:], 20)], 60 - s["x"], 33 - s["y"]))
    for left in (True, False):                                      # ...the half of them that is out of the rocks: on the right side the left one
        for n in ("l0", "l1", "r0", "r1"):
            p, s = fry(n)
            p = whole(p)
            out.append(([p[:, :20] if left else p[:, 20:]], 60 - s["x"] - (0 if left else 20), 33 - s["y"]))
    for n in ("bottle0", "bottle2"):
        p, s = px(n)
        out.append(([whole(p)], 160 - s["x"], 306 - s["y"]))
    for n in ("spray0", "spray1", "spray2"):
        p, s = px(n)
        out.append(([whole(p)], 160 - s["x"], 306 - s["y"]))
    for n, x, y in (("curl1", 160, 301), ("curl-l", 160, 301), ("flat", 160, 308)):
        p, s = px(n)
        out.append(([whole(p)], x - s["x"], y - s["y"]))
    pink, brass, foam = near(pal, 255, 150, 136), near(pal, 190, 110, 30), near(pal, 255, 255, 255)
    for rows, key in ((DROP, dict(W=foam)), (CONE, dict(P=pink, C=brass))):
        out.append(([whole(np.array([[key.get(c, HOLE) for c in r] for r in rows], np.uint8))], 1 if rows is DROP else 3, 2 if rows is DROP else 0))
    white, grey = near(pal, 255, 255, 255), near(pal, 168, 190, 214)
    for f in FEATHERS:                                              # (a gull that was hit: at its place, over whatever is there)
        q = np.array([[dict(W=white, g=grey).get(c, HOLE) for c in r for _ in (0, 1)] for r in f.split("|") for _ in (0, 1)], np.uint8)
        out.append(([q], 12, 6))
    # his head under the board: as much of it as is down, from its lower end
    a, b = px("peek-l")[0].copy(), px("peek-r")[0].copy()
    ink = near(pal, 16, 12, 34)
    for i, q in enumerate((a, b)):                                  # (his right fin's place begins at 176: there he is behind it. What stood in it kept the fin as it was, and put it back)
        wide = (q[:, 32:] != HOLE).any(1) | (np.arange(len(q)) < 16) & (q[:, 31] != HOLE)
        q = q[:, :32]
        q[wide, 31] = ink
        a, b = (q, b) if i == 0 else (a, q)
    for q in (a, b):
        for h in (9, 18, 27, a.shape[0]):
            p, l = q[len(q) - h:], a[len(a) - h:]
            out.append(([l] if (p == l).all() or h < 27 else [l, over(l, p)], 0, 0))
    out += [([p], 0, 0) for p in mouths]
    # (a box in slices of a dozen lines: one that has not the time for all of it is made in as many images as that takes, where nobody sees it)
    def slices(p):                                                # (nine lines a part, from the same line in every picture of a box: what two of them have alike is there once)
        out_ = []
        for at in range(0, len(p), BAND):
            q = np.full_like(p, HOLE)
            q[at:at + BAND] = p[at:at + BAND]
            if (q != HOLE).any():
                out_.append(q[:at + BAND])
        return out_
    out += [(slices(p), 0, 0) for _, _, _, pics, _ in stand for p in pics]
    assert len(out) == NPIC, len(out)
    _M["pics"] = [([q if isinstance(q, tuple) else (q, 0) for q in parts], hx, hy) for parts, hx, hy in out]
    return _M["pics"]


def drawn(k, sprites, pal):
    """Picture k as it comes out of its parts, HOLE where there is nothing."""
    import numpy as np
    parts, _, _ = pictures(sprites, pal)[k]
    h, w = max(p.shape[0] for p, _ in parts), max(x + p.shape[1] for p, x in parts)
    a = np.full((h, w), HOLE, np.uint8)
    for p, x in parts:
        win = a[:p.shape[0], x:x + p.shape[1]]
        win[p != HOLE] = p[p != HOLE]
    return a


# whose pictures are in FFL_MAP1's segment, whose in the colours', whose behind the clips, a slot's or a box's; the others' are in the ball's chunk
PLACES = dict(BOX="FFLP_THERE", CLAM="FFLP_CLIPS", PIT="FFLP_CLIPS", SHOAL="FFLP_LIT", BOTTLE="FFLP_LIT", PEEK="FFLP_LIT", LAD="FFLP_LIT", LINE=None, BILL=None)


def place(k):
    """Which of them picture k is in."""
    n = next(n for n, (lo, hi) in SPAN.items() if lo <= k < hi)
    if n == "BOX":
        at = FIRST["BOX"]
        for b, v in BOXES:
            if at <= k < at + len(v):
                n = b if b in PLACES else n
            at += len(v)
    return PLACES.get(n)


BAND = 9                                                         # lines of a picture that three registers reach with a byte each


def code(p):
    """A part as 8086 code of its own, with holes: DS:DI = its first address, 80 to a line, DX = the map mask's port; it keeps DX, and ends in a far return. Nine lines at a time, which are DI's, SI's and
    BX's to reach with a byte: every address that is whole its commonest colour on all four planes, then a plane at a time what is another, and what stands by itself in an address that has a hole. CX
    has the two colours of the nine lines that save the most, AX what is wanted now. -> (bytes, clocks)"""
    out, t, gone, y0 = bytearray(), 0, 0, 0
    FETCH, STORE = 4, 6                                          # clocks a byte of code, and one to a card that holds the bus two

    def emit(b, more=0):
        nonlocal t
        out.extend(b)
        t += FETCH * len(b) + more

    def put(op, reg, a, imm=b""):                                # op [DI, SI or BX + a byte], reg or imm
        emit(bytes((op, (0x45, 0x44, 0x47)[a >> 8] | reg << 3, (a & 255) - 128 & 255)) + imm, STORE * (1 + (op & 1)))
    for y0 in range(0, p.shape[0], BAND):
        band, com, rest = p[y0:y0 + BAND], {}, [{} for _ in range(4)]
        for y in range(band.shape[0]):
            for x in range(p.shape[1] // 4):
                v, a = [int(q) for q in band[y, 4 * x:4 * x + 4]], 80 * y + x
                if HOLE not in v:
                    com[a] = C.Counter(v).most_common(1)[0][0]
                for k, q in enumerate(v):
                    if q != HOLE and q != com.get(a):
                        rest[k][a] = q
        plan = []
        for mask, d in [(15, com)] + [(1 << k, r) for k, r in enumerate(rest)]:
            words, ones, ads, i = {}, {}, sorted(d), 0
            while i < len(ads):
                a, two = ads[i], i + 1 < len(ads) and ads[i + 1] == ads[i] + 1
                (words if two else ones).setdefault(d[a] | d[a + 1] << 8 if two else d[a], []).append(a)
                i += 1 + two
            if d:
                plan.append((mask, words, ones, max(ads)))
        if not plan:
            continue
        on = 80 * y0 + 128 - gone
        gone += on
        emit(b"\x81\xC7" + struct.pack("<H", on))                 # add di, on; lea si, [di + 256]; lea bx, [di + 512]
        most = max(q[3] for q in plan)
        assert most < 768
        emit(b"\x8D\xB5\0\1" * (most > 255) + b"\x8D\x9D\0\2" * (most > 511))
        n1, n2 = C.Counter(), C.Counter()
        for _, words, ones, _ in plan:
            n1.update({v: len(at) for v, at in ones.items()})
            n2.update({v: len(at) for v, at in words.items()})
        often = sorted(n1, key=lambda v: (-n1[v], v))[:8]
        pairs = [(a, b) for a in often for b in often if a != b] + [(v & 255, v >> 8) for v in sorted(n2, key=lambda v: (-n2[v], v))[:10]]
        cx = max(((n1[a] + (n1[b] if a != b else 0) + 2 * n2[a | b << 8] - 3, -a, -b) for a, b in pairs), default=(0, 0, 0))
        reg = {}                                                 # a byte register's number -> its colour: AL 0, CL 1, AH 4, CH 5
        if cx[0] > 0:
            reg[1], reg[5] = -cx[1], -cx[2]
            emit(bytes((0xB9, reg[1], reg[5])))

        def single(v, at):
            have = next((r for r, q in reg.items() if q == v), None)
            for a in at:
                put(0xC6, 0, a, bytes((v,))) if have is None else put(0x88, have, a)
        for mask, words, ones, _ in plan:
            emit(bytes((0xB0, mask, 0xEE)), 8)                   # mov al, mask / out dx, al
            reg[0] = mask
            for v in [v for v in ones if v in reg.values()]:
                single(v, ones.pop(v))
            for v, at in sorted(words.items(), key=lambda q: (-len(q[1]), q[0])):
                lo, hi = v & 255, v >> 8
                have = next((r for r in (0, 1) if (reg.get(r), reg.get(r + 4)) == (lo, hi)), None)
                if have is None:
                    if 2 * len(at) - 3 + sum(len(ones.get(q, ())) for q in {lo, hi}) + (hi == reg.get(4) or lo == reg[0]) <= 0:
                        for a in at:
                            put(0xC7, 0, a, bytes((lo, hi)))
                        continue
                    emit(bytes((0xB0, lo)) if hi == reg.get(4) else bytes((0xB4, hi)) if lo == reg[0] else bytes((0xB8, lo, hi)))
                    reg[0], reg[4], have = lo, hi, 0
                for a in at:
                    put(0x89, have, a)
                for q in {lo, hi} & set(ones):
                    single(q, ones.pop(q))
            for v, at in sorted(ones.items(), key=lambda q: (-len(q[1]), q[0])):
                if len(at) > 2:
                    emit(bytes((0xB0, v)))
                    reg[0] = v
                single(v, at)
    out.append(0xCB)
    return bytes(out), t + 60


def ran(s, org, glass):
    """The 8088, on the host, as much of it as code() writes: onto glass (addresses x 4)."""
    b, at, mask = [0] * 8, 0, 0                                   # AL CL DL BL AH CH DH BH
    di, si, bx = org, None, None
    while True:
        op, m, d = s[at], *(s[at + 1:at + 3] + b"\0\0")[:2]
        if op == 0xCB:
            return
        if op == 0xEE:
            mask, at = b[0], at + 1
        elif op in (0xB0, 0xB4):
            b[op & 7], at = m, at + 2
        elif op in (0xB8, 0xB9):
            b[op & 1], b[4 + (op & 1)], at = m, d, at + 3
        elif op == 0x81 and m == 0xC7:
            di, at = di + (d | s[at + 3] << 8), at + 4
        elif op == 0x8D:
            v = di + (d | s[at + 3] << 8)
            si, bx, at = (v, bx, at + 4) if m == 0xB5 else (si, v, at + 4)
        else:
            a, r, at = {5: di, 4: si, 7: bx}[m & 7] + (d ^ 128) - 128, m >> 3 & 7, at + 3
            assert m & 0xC0 == 0x40
            if op in (0xC6, 0xC7):
                v, at = s[at:at + op - 0xC5], at + op - 0xC5
            else:
                v = {0x88: (b[r],), 0x89: (b[r], b[r + 4]) if op == 0x89 else ()}[op]
            for k, q in enumerate(v):
                for p in range(4):
                    if mask >> p & 1:
                        glass[a + k, p] = q


def loose_block(sprites, pal, base, base2, base3, base4):
    """The pictures as the VGA's module reads them, to lie at `base` of the ball's chunk, and the boxes' at `base2` of the colours' -> (bytes, FFLP_SIZE bytes a picture, each one's clocks,
    the bytes that lie at `base2` of FFL_MAP1's, those at `base3` of the colours', and those at `base4` of the clips'). A picture is a list: where a part begins in it (addresses), its stream; and 0FFFFh."""
    A = F.A
    out, them = [], {}
    for at, there in ((base, None), (base2, "FFLP_THERE"), (base3, "FFLP_LIT"), (base4, "FFLP_CLIPS")):
        b, some = some_loose(sprites, pal, [k for k in range(NPIC) if place(k) == there], at, A["FFLP_PARTS"] | (A[there] if there else 0))
        out.append(b)
        them.update(some)
    return out[0], b"".join(them[k][0] for k in range(NPIC)), [them[k][1] for k in range(NPIC)], out[1], out[2], out[3]


def some_loose(sprites, pal, which, base, flags):
    """Those pictures' parts, to lie at `base`. -> (bytes, {a picture: (its record, its clocks)})"""
    import numpy as np
    A, pics = F.A, pictures(sprites, pal)
    lists, datas, out = bytearray(), bytearray(), {}                  # (a part is code: 48 clocks an address for a stream's 125, and 1.7 bytes for one)
    size = sum(4 * len(pics[k][0]) + 2 for k in which)
    for k in which:
        (parts, hx, hy), a, t = pics[k], drawn(k, sprites, pal), 0
        assert a.shape[1] // 4 < A["FFLP_LIT"]
        rec = struct.pack("<BBbbH", a.shape[1] // 4 | flags, a.shape[0], hx, hy, base + len(lists))
        glass = np.full((80 * 80, 4), HOLE, np.uint8)
        for p, x in parts:
            y = int((p != HOLE).any(1).argmax())                    # (from its own first line: a part of two pictures may stand higher in the one)
            d, c = code(p[y:])
            t += c
            if datas.find(d) < 0:
                datas += d
            assert x % 4 == 0
            lists += struct.pack("<HH", 80 * y + x // 4, base + size + datas.find(d))
            ran(d, 80 * y + x // 4, glass)
        lists += b"\xff\xff"
        out[k] = rec, t
        assert (glass.reshape(80, 320)[:a.shape[0], :a.shape[1]] == a).all() and (glass != HOLE).sum() == (a != HOLE).sum(), "picture %d's streams do not draw it" % k
    assert len(lists) == size
    for n_, (lo, hi) in ((q, v) for q, v in SPAN.items() if v[0] in which):   # (every picture of a slot has room in its place)
        w, h = SAVE.get(n_, CELL)[2:]
        for k in range(lo, hi):
            a = drawn(k, sprites, pal)
            assert a.shape[1] // 4 <= w and a.shape[0] <= h, "picture %d is %s, over %s's place" % (k, a.shape, n_)
    return bytes(lists + datas), out


def loose_records(first, side_y, recs, spout):
    """FFLO_*, to lie where FFBK_LOOSE says; the offset of the pictures is reckoned from there. Behind them, where the spout's block is in the clips' segment."""
    A = F.A
    at = lambda q: (side_y + q[1]) * 80 + q[0]                      # noqa: E731
    own = dict(MOUTH=SAVE["MOUTH"])
    keep = {n: at(SAVE[n]) for n in SLOTS if n not in ("MOUTH", "BOX")}
    b = b"".join(struct.pack("<BBHHH", *own.get(n, CELL)[2:], at(own.get(n, CELL)), keep.get(n, 0), keep.get(n, 0)) for n in SLOTS)
    return lambda los: struct.pack("<HBBH", first, len(SLOTS), len(recs) // A["FFLP_SIZE"], los + A["FFLO_SLOTS"] + len(b)) + b + recs + struct.pack("<H", spout)
