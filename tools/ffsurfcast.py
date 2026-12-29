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
# what the plate has. A clam that shuts is 959 addresses, three images' work: hers are the fin and the pearl
BOXES = [("BOAT", ["wreckfin", "gold0"]), ("MORAY", ["moray-out", "moray-in", "moray-hit", "moray-bare"]), ("CAR", [None, "car-open", "car-in"]),
         ("SPLAT", [None] + list(SPLATS.values())), ("CLAM", ["clam-open", "clam-pearl"])]


GOLD = ("       oo      ", "     oo.oo  o  ", "   oo.oooo.ooo ", "  o.ooo.oo.oo.o", " oo.oo.ooo.ooo.", "oo.ooo.oo.oo.oo", ".o.oo.ooo.oo.o.")


def near(pal, r, g, b):
    """The nearest of the 48 colours every look has (the page's own)."""
    return min(range(1, 48), key=lambda i: (int(pal[i][0]) - r) ** 2 + (int(pal[i][1]) - g) ** 2 + (int(pal[i][2]) - b) ** 2)


def gold(pal, k):
    """What was behind the duck, and a glint on it."""
    o, dot, w = near(pal, 255, 200, 60), near(pal, 190, 110, 30), near(pal, 255, 255, 255)
    px = bytes((w if (3 * i + 5 * j + 7 * k) % 23 == 0 else o if c == "o" else dot) if c != " " else 0 for j, r in enumerate(GOLD) for i, c in enumerate(r))
    return dict(x=254, y=586, w=15, h=7, raw=px)


def boxes(bare, sprites, pal, used):
    """-> [(name, x, y, [a picture, HOLE where the plate is let be])]: of each box the addresses that any two of its pictures have another, whole; none that a flipper or a display writes."""
    import numpy as np
    import base64
    extra = {"gold0": gold(pal, 0)}
    out = []

    def lay(pic, q):
        n, dy = q if isinstance(q, tuple) else (q, 0)
        s = extra.get(n) or sprites[n]
        px = np.frombuffer(s.get("raw") or base64.b64decode(s["px"]), np.uint8).reshape(s["h"], s["w"])
        win = pic[s["y"] + dy:s["y"] + dy + s["h"], s["x"]:s["x"] + s["w"]]
        win[px[:, :win.shape[1]] != 0] = px[:, :win.shape[1]][px[:, :win.shape[1]] != 0]
    order = ["CLAM", "MORAY", "BOAT", "CAR", "SPLAT"]               # (as ffsurf.py CAST paints them on the plate: where two meet by a pixel each has the other as a game begins)
    for name, poses in BOXES:
        pics = []
        for q in poses:
            pic = bare.copy()
            for n in order:
                z = q if n == name else dict(BOXES)[n][0]
                if z:
                    lay(pic, z)
            mid = pic[200:424]                                      # (between the ends no colour is an end's: a view of the other end has it another)
            for e in [e for e in np.unique(mid) if 48 <= e < 64 or e >= 192]:
                mid[mid == e] = near(pal, *(int(v) for v in pal[e]))
            pics.append(pic)
        t = np.stack(pics)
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
FIRST = dict(DIVER=0, SHOAL=12, LEAD=16, BOTTLE=24, PUFF=26, FEATHER=36, PEEK=39, MOUTH=47, BOX=53)
NPIC = 53 + sum(len(v) for _, v in BOXES)
SLOTS = ("DIVER", "SHOAL", "BOTTLE", "PUFF", "PEEK", "MOUTH", "BOX")
SPAN = dict(DIVER=(0, 12), SHOAL=(12, 24), BOTTLE=(24, 26), PUFF=(26, 39), PEEK=(39, 47), MOUTH=(47, 53), BOX=(53, NPIC))
# ONE CELL FOR THE FIVE AND THE BOXES, for one of them is made in an image: (column, line, addresses, lines); and beside it a place each for the plate under it. All of
# it in the 64 addresses beside the compose buffer; what is left of those is the flippers' (strips())
CELL = (16, 0, 16, 46)
SAVE = dict(DIVER=(32, 0, 11, 21), SHOAL=(43, 0, 11, 25), PUFF=(54, 0, 12, 27), PEEK=(66, 0, 9, 33), BOTTLE=(16, 46, 7, 14), MOUTH=(32, 27, 14, 17))
HOLE = 255
_M = {}


def strips():
    """[(column, line, addresses)]: what the cells leave, line by line."""
    used = [bytearray(80) for _ in range(F.SIDE_H)]
    for c, r, w, h in [CELL] + list(SAVE.values()):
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


def spray(pal, k):
    """The column of water under a ball that is blown up from the pit: sixteen by twenty-seven, two of them."""
    import numpy as np
    foam, spray_, wet = near(pal, 255, 255, 255), near(pal, 150, 220, 240), near(pal, 12, 104, 160)
    a = np.zeros((27, 16), np.uint8)
    for y in range(27):
        w = 3 + y * 5 // 26
        for x in range(-w, w):
            q, e = (x * 7 + y * 5 + k * 4) % 9, abs(x + .5) / w
            if e > .75 and (q % 2 or y > 23):
                continue
            a[y, 8 + x] = foam if e > .8 or q < 3 else spray_ if q < 6 else wet
    return a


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
        p, s = px("fry" + n)
        out.append(([(whole(p)[:, :20], 0), (whole(p)[:, 20:], 20)], 60 - s["x"], 33 - s["y"]))
    for left in (True, False):                                      # ...the half of them that is out of the rocks: on the right side the left one
        for n in ("l0", "l1", "r0", "r1"):
            p, s = px("fry" + n)
            p = whole(p)
            out.append(([p[:, :20] if left else p[:, 20:]], 60 - s["x"] - (0 if left else 20), 33 - s["y"]))
    for n in ("bottle0", "bottle2"):
        p, s = px(n)
        out.append(([whole(p)], 160 - s["x"], 306 - s["y"]))
    for n in ("spray0", "spray1", "spray2"):
        p, s = px(n)
        out.append(([whole(p)], 160 - s["x"], 306 - s["y"]))
    for k in (0, 1):
        a = spray(pal, k)
        out.append(([np.where(a == 0, HOLE, a)], 8, -5))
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
    def slices(p):
        n, at, out_ = (p != HOLE).reshape(p.shape[0], -1, 4).any(2).sum(1), 0, []
        while at < len(p):
            e = at + 1
            while e < len(p) and n[at:e + 1].sum() <= 110:
                e += 1
            q = np.full_like(p, HOLE)
            q[at:e] = p[at:e]
            if n[at:e].any():
                out_.append(q[:e])
            at = e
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


def stream(p):
    """A part as the cast's writer runs one (tools/ffcast.py stream()), with holes: every address that is whole its commonest colour on all four planes, then a plane at a time what is
    another, and what stands by itself in an address that has a hole. Reckoned from the part's first line and its left edge. -> (bytes, clocks)"""
    A = F.A
    full, com, rest = [], {}, [{} for _ in range(4)]
    for y in range(p.shape[0]):
        for x in range(p.shape[1] // 4):
            v, a = [int(q) for q in p[y, 4 * x:4 * x + 4]], 80 * y + x
            if HOLE not in v:
                com[a] = C.Counter(v).most_common(1)[0][0]
                full.append(a)
            for k, q in enumerate(v):
                if q != HOLE and q != com.get(a):
                    rest[k][a] = q
    out, t = bytearray(), C.T_ALL
    for mask, d in [(15, com)] + [(1 << k, r) for k, r in enumerate(rest)]:
        if d:
            r = C.runs(sorted(d))
            way = [C.items(0, r, d)]
            one, many = [q for q in r if q[1] == 1], [q for q in r if q[1] > 1]
            head = bytes((mask, A["FFCE_PASS"]))
            best = head + way[0][0], C.T_PASS + way[0][1]
            if len(one) > 2 and many:
                q, z = C.items(0, one, d), C.items(0, many, d)
                two = head + q[0] + head + z[0], 2 * C.T_PASS + q[1] + z[1]
                best = min(best, two, key=lambda w: w[1] + 4 * len(w[0]))
            out += best[0]
            t += best[1]
    return bytes(out + bytes((0, A["FFCE_END"]))), t


def loose_block(sprites, pal, base, base2):
    """The pictures as the VGA's module reads them, to lie at `base` of the ball's chunk, and the boxes' at `base2` of the colours' -> (bytes, FFLP_SIZE bytes a picture, each one's clocks,
    the boxes' bytes). A picture is a list: where a part begins in it (addresses), its stream; and 0FFFFh."""
    A, n = F.A, FIRST["BOX"]
    b, recs, clocks = some_loose(sprites, pal, 0, n, base, A["FFLP_PARTS"])
    b2, recs2, clocks2 = some_loose(sprites, pal, n, NPIC, base2, A["FFLP_PARTS"] | A["FFLP_THERE"])
    return b, recs + recs2, clocks + clocks2, b2


def some_loose(sprites, pal, first, past, base, flags):
    import numpy as np
    A, pics = F.A, pictures(sprites, pal)[first:past]
    lists, datas, recs, clocks = bytearray(), bytearray(), bytearray(), []
    size = sum(4 * len(parts) + 2 for parts, _, _ in pics)
    for k, (parts, hx, hy) in enumerate(pics, first):
        a, t = drawn(k, sprites, pal), 0
        recs += struct.pack("<BBbbH", a.shape[1] // 4 | flags, a.shape[0], hx, hy, base + len(lists))
        glass = np.full((80 * 80, 4), HOLE, np.uint8)
        for p, x in parts:
            y = int((p != HOLE).any(1).argmax())                    # (from its own first line: a part of two pictures may stand higher in the one)
            d, c = stream(p[y:])
            t += c
            if datas.find(d) < 0:
                datas += d
            assert x % 4 == 0
            lists += struct.pack("<HH", 80 * y + x // 4, base + size + datas.find(d))
            C.played(d, 0, 80 * y + x // 4, glass)
        lists += b"\xff\xff"
        clocks.append(t)
        assert (glass.reshape(80, 320)[:a.shape[0], :a.shape[1]] == a).all() and (glass != HOLE).sum() == (a != HOLE).sum(), "picture %d's streams do not draw it" % k
    assert len(lists) == size
    for n_, (lo, hi) in ((q, v) for q, v in SPAN.items() if first <= v[0] < past):   # (every picture of a slot has room in its place)
        w, h = SAVE.get(n_, CELL)[2:]
        for k in range(lo, hi):
            a = drawn(k, sprites, pal)
            assert a.shape[1] // 4 <= w and a.shape[0] <= h, "picture %d is %s, over %s's place" % (k, a.shape, n_)
    return bytes(lists + datas), bytes(recs), clocks


def loose_records(first, side_y, recs):
    """FFLO_*, to lie where FFBK_LOOSE says; the offset of the pictures is reckoned from there."""
    A = F.A
    at = lambda q: (side_y + q[1]) * 80 + q[0]                      # noqa: E731
    own = dict(MOUTH=SAVE["MOUTH"])
    keep = {n: at(SAVE[n]) for n in SLOTS if n not in ("MOUTH", "BOX")}
    b = b"".join(struct.pack("<BBHHH", *own.get(n, CELL)[2:], at(own.get(n, CELL)), keep.get(n, 0), keep.get(n, 0)) for n in SLOTS)
    return lambda los: struct.pack("<HBBH", first, len(SLOTS), len(recs) // A["FFLP_SIZE"], los + A["FFLO_SLOTS"] + len(b)) + b + recs
