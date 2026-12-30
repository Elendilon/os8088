#!/usr/bin/env python3
"""EIGHT WAYS on the small cards: the boxes cut, the pictures packed and priced, the files and the sheets written. scards.py calls it."""
import json
import os

import scards as C
import sprops as M
from spen import *  # noqa: F401,F403
from PIL import Image, ImageDraw

PR = os.path.join(C.OUT, "props")


def box_of(card, r):
    """The part of the card a prop's pictures touch, one pixel over: whatever it is asked to draw lies in it."""
    x0, y0, x1, y1 = card.w, card.h, 0, 0
    for q in r["poses"]:
        P = Pen(card)
        r["fn"](P, q)
        ys, xs = np.nonzero(P.buf != HOLE)
        if len(ys):
            x0, y0, x1, y1 = min(x0, xs.min()), min(y0, ys.min()), max(x1, xs.max() + 1), max(y1, ys.max() + 1)
    return max(0, x0 - 1), max(0, y0 - 1), min(card.w, x1 + 1), min(card.h, y1 + 1)


def cut(card, plates):
    """What the poses change, out to whole bytes and whole scroll rows: tools/ffk640.py's boxed()."""
    d = np.any([p != plates[0] for p in plates[1:]], 0)
    ys, xs = np.nonzero(d)
    b, w = PERB[card.name], ROWL[card.name]
    return int(xs.min()) // b * b, int(ys.min()) // w * w, -(-(int(xs.max()) + 1) // b) * b, -(-(int(ys.max()) + 1) // w) * w


def boxes(card, ground):
    """Every prop's poses, each cut out of the table painted again. -> {id: (box, {pose: pixels})}"""
    out = {}
    for r in M.PROPS:
        wn = box_of(card, r)
        ps = {}
        for q in r["poses"]:
            b = C.plate(card, {r["id"]: q}, wn)
            a = ground.copy()
            a[wn[1]:wn[3], wn[0]:wn[2]] = b[wn[1]:wn[3], wn[0]:wn[2]]
            ps[q] = a
        first = ps[r["poses"][0]]
        assert (first == ground).all(), "%s's first pose is not the plate, on %s: %d" % (r["id"], card.name, (first != ground).sum())
        x0, y0, x1, y1 = cut(card, list(ps.values()))
        out[r["id"]] = ((x0, y0, x1, y1), {q: a[y0:y1, x0:x1].copy() for q, a in ps.items()})
        names = list(ps)
        for i, p in enumerate(names):
            for q in names[i + 1:]:
                n = int((ps[p] != ps[q]).sum())
                assert n >= 6, "%s: %s and %s are one picture on %s (%d)" % (r["id"], p, q, card.name, n)
    return out


def loose(card):
    """{id: {picture: (pixels with HOLEs, whole bytes across; its left edge from its place, world pixels; its first line from it, card lines)}}"""
    import cast
    out, b = cast.solid(card), PERB[card.name]
    for pid, fn, names, _, _ in M.loose():
        if pid in out:                                     # (a stamp: no holes, and no mask)
            continue
        ps = {}
        for q in names:
            for dx in (0, 1, -1, 2, -2):                   # (moved a pixel or two, if that makes it a byte narrower)
                P, M.LX = Pen(card), 64 + dx
                fn(P, q)
                M.LX = 64
                ys, xs = np.nonzero(P.buf != HOLE)
                x0, x1 = int(xs.min()) // b, -(-(int(xs.max()) + 1) // b)
                if x1 - x0 <= 8:
                    break
            w = next(v for v in (4, 6, 8, 10, 12) if v >= x1 - x0)                                         # the writer knows three widths
            x0 -= (w - (x1 - x0)) // 2
            assert w <= 8, "%s %s is %d bytes wide on %s" % (pid, q, w, card.name)
            ps[q] = (P.buf[ys.min():ys.max() + 1, x0 * b:(x0 + w) * b].copy(), x0 * 4 - M.LX, int(ys.min()) - card.line(M.LL))
        out[pid] = ps
    return out


def packed(card, a):
    n = PERB[card.name]
    bits = 8 // n
    o = np.zeros((a.shape[0], a.shape[1] // n), np.uint8)
    for k in range(n):
        o |= (a[:, k::n].astype(np.uint8) & (3 if n == 4 else 1)) << (8 - bits * (k + 1))
    return o


def size(card, bx, ps):
    x0, y0, x1, y1 = bx
    return (x1 - x0) // PERB[card.name] * (y1 - y0) * len(ps)


def priced(card, item, keep, own):
    """The bytes a prop's poses `keep` take. own: each pose but the first kept by its own scroll rows (what it changes), not whole."""
    (x0, y0, x1, y1), ps = item
    b, w = PERB[card.name], ROWL[card.name]
    ps = [ps[q] for q in ps if q in keep]
    if len(ps) < 2:
        return 0
    d = np.any([p != ps[0] for p in ps[1:]], 0)            # (fewer poses may change less of it)
    ys, xs = np.nonzero(d)
    n = -(-(int(xs.max()) + 1) // b) - int(xs.min()) // b
    rows = lambda ys: -(-(int(ys.max()) + 1) // w) * w - int(ys.min()) // w * w                                              # noqa: E731
    if not own:
        return n * rows(ys) * len(ps)
    return n * (rows(ys) + sum(rows(np.nonzero(p != ps[0])[0]) for p in ps[1:]))


def fits(card, bx, ls, room, own):
    """Leaves things out by sprops.DROP till it is under `room`: ({prop: its poses that are kept}, bytes of boxes, bytes of loose pictures and masks, [what went])."""
    keep = {k: list(v[1]) for k, v in bx.items()}
    lkeep = {k: list(v) for k, v in ls.items()}
    gone, todo = [], list(M.DROP)
    while True:
        a = sum(priced(card, bx[k], q, own) for k, q in keep.items())
        b = sum((1 + (HOLE in ls[k][q][0])) * ls[k][q][0].shape[0] * ls[k][q][0].shape[1] // PERB[card.name] for k, v in lkeep.items() for q in v)
        if a + b <= room or not todo:
            return keep, lkeep, a, b, gone
        k, q = todo.pop(0)
        if k not in keep and k not in lkeep and k not in ("eyes", "breath"):
            continue
        for n in (["eye_l", "eye_r"] if k == "eyes" else ["breath%d" % j for j in range(8)] if k == "breath" else [k]):
            o = lkeep if n in lkeep else keep
            if q is None:
                o[n] = o[n][:1] if n in keep else []
            elif q in o[n]:
                o[n].remove(q)
        gone.append(k + (" " + q if q else " (all)"))


def meetings(bx):
    q = [(k, *v[0]) for k, v in bx.items()]
    return [(a[0], b[0]) for i, a in enumerate(q) for b in q[i + 1:] if a[1] < b[3] and b[1] < a[3] and a[2] < b[4] and b[2] < a[4]]


def contact(card, ground, bx, ls, path, z=3, width=1500):
    rows = []
    for r in M.PROPS:
        (x0, y0, x1, y1), ps = bx[r["id"]]
        m = (4 * card.sx, int(3 * card.sy))
        w = (max(0, x0 - m[0]), max(0, y0 - m[1]), min(card.w, x1 + m[0]), min(card.h, y1 + m[1]))
        ts = []
        for q, p in ps.items():
            g = ground.copy()
            g[y0:y1, x0:x1] = p
            ts.append(C.look(card, g[w[1]:w[3], w[0]:w[2]], z))
        rows.append(("%s: %s  %d" % (r["id"], " ".join(ps), size(card, bx[r["id"]][0], ps)), ts))
    for pid, ps in ls.items():
        ts = []
        for q, (p, _, _) in ps.items():
            for bg in ((1, 0) if card.name == "cga" else (0,)):
                ts.append(C.look(card, np.where(p == HOLE, bg if card.name == "cga" else pattern("stag", *np.meshgrid(np.arange(p.shape[1]), np.arange(p.shape[0]))), p), z))
        rows.append(("loose %s: %s" % (pid, " ".join(ps)), ts))
    x, y, hh, at = 4, 4, 0, []
    for name, ts in rows:
        w = max(sum(t.width + 4 for t in ts), 6 * len(name))
        if x + w > width and x > 4:
            x, y, hh = 4, y + hh + 18, 0
        at.append((x, y))
        x, hh = x + w + 12, max([hh] + [t.height for t in ts])
    o = Image.new("RGB", (width, y + hh + 18), (60, 60, 74))
    d = ImageDraw.Draw(o)
    for (name, ts), (x, y) in zip(rows, at):
        d.text((x, y), name, fill=(235, 235, 235))
        for t in ts:
            o.paste(t, (x, y + 12))
            x += t.width + 4
    o.convert("P", palette=Image.ADAPTIVE, colors=16).save(path, optimize=True)


# ===================================================================== whole views, with a ball in them
def ball(P, x, line, turn=0.4):
    """What a ball must have to be found over all four colours, and a stand-in till the table has its own: a light line round a dark one, and a face half
    light and half dark. Over white it is the dark that shows, over the sea the light, over his skin both. 16 x 13, a frame's size."""
    P.at(x, line, 1.0, math.degrees(turn))
    P.put(ell(0, 0, 8.0), 3, 1)
    P.put(ell(0, 0, 6.8), 0, 0)
    P.put(ell(0, 0, 5.4), 3, 1, name="ball")
    P.put(box(-9, -0.6, 9, 9), 2, 0, clip="ball")
    P.put(box(-9, 1.4, 9, 9), 0, 0, clip="ball")


BALLS = [(130, 250), (160, 212), (192, 225), (178, 276), (176, 160), (222, 130), (160, 299), (132, 304), (12, 250), (306, 140), (60, 150), (108, 200), (84, 330), (200, 352), (160, 392), (246, 250)]


def scene(card, ground, bx, ls, poses=(), things=(), balls=()):
    """The table with props in other poses, loose things [(id, picture, x, line)] and balls (x, line)."""
    a = ground.copy()
    for k, q in dict(poses).items():
        (x0, y0, x1, y1), ps = bx[k]
        a[y0:y1, x0:x1] = ps[q]
    for pid, q, x, y in things:
        p, hx, hy = ls[pid][q]
        X, Y = (int(round(x / 4.0)) * 4 + hx) * card.sx, card.line(y) + hy
        for j in range(p.shape[0]):
            for i in range(p.shape[1]):
                if p[j, i] != HOLE and 0 <= Y + j < card.h and 0 <= X + i < card.w:
                    a[Y + j, X + i] = p[j, i]
    P = Pen(card, a)
    for b in balls:
        ball(P, *b)
    return a


VIEWS = dict(cga=(192, (0, 118, 262, 448)), herc=(200, (0, 118, 262, 440)))
PLAY = [  # the four views, each a moment of a game: (poses, loose things, balls)
    (dict(eye_l="upright", eye_r="upright", mouth="smile", pelican="throw", boy="nod", fin_left3="up1", fin_right3="rest", gull0="on", sun="r1"), [("gull", "upr", 124, 98), ("gull", "hitr", 192, 98), ("gull", "downl", 164, 168)], [(214, 96)]),
    (dict(eye_l="downleft", eye_r="downleft", mouth="smile", pelican="puff2", boy="idle", fin_left="up2", fin_left2="rest", surf_l="b", legs="twob"), [("gull", "levelr", 152, 168), ("bottle", "b0", 214, 303)], [(120, 270)]),
    (dict(peek="l", fin_right="down1", push="on", breath7="off", finlamp0="on", finlamp1="on", fin_left4="rest"), [("diver", "l0", 196, 392)], [(112, 380)]),
    (dict(clam="pearl", fin_left4="down1", fin_right4="rest", moray="hit", boatfin="gold", eye="e1", breath7="off", breath6="off", breath5="off", finlamp0="on", finlamp1="on", finlamp4="on", shoal_l="a"), [], [(196, 566)])]


def views(card, ground, bx, ls, path, z=2, mood=0, play=PLAY, cols=2):
    n, tops = VIEWS[card.name]
    ims = []
    for top, (poses, things, balls) in zip(tops, play):
        a = scene(card, ground, bx, ls, poses, things, balls)
        ims.append(C.look(card, a[card.line(top):card.line(top) + int(round(n * card.sy))], z, mood))
    w, h = ims[0].width, max(i.height for i in ims)
    r = -(-len(ims) // cols)
    o = Image.new("RGB", (cols * (w + 8) - 8, r * (h + 8) - 8), (70, 70, 80))
    for k, im in enumerate(ims):
        o.paste(im, (k % cols * (w + 8), k // cols * (h + 8)))
    o.convert("P", palette=Image.ADAPTIVE, colors=8).save(path, optimize=True)


# ===================================================================== the files
def world(bx):
    """A prop's box on both cards as one box of the world: [x, y, w, h], the form tools/ffesc.py's card_prop() reads."""
    c, h = bx["cga"], bx["herc"]
    x0, x1 = min(c[0], h[0] // 2), max(c[2], h[2] // 2)
    y0, y1 = min(c[1], int(h[1] / HY)), max(c[3], int(math.ceil(h[3] / HY)))
    return [x0, y0, x1 - x0, y1 - y0]


def write(data):
    """data: {card: (ground, boxes, loose)}. out/ew-<card>-plate.png, out/ew-props.json, out/props/<id>-<card>.png."""
    import cast
    os.makedirs(PR, exist_ok=True)
    for f in os.listdir(PR):
        os.remove(os.path.join(PR, f))
    recs = []
    for r in M.PROPS:
        b = world({cn: d[1][r["id"]][0] for cn, d in data.items()})
        o = {q: r[q] for q in ("id", "kind", "cls", "driver", "often")}
        o.update(poses=r["poses"], rest=r["poses"][0], cards=list(CARDS), box=b, cut={cn: list(d[1][r["id"]][0]) for cn, d in data.items()}, bytes={}, strip={})
        for cn, (g, bx, _) in data.items():
            card = CARDS[cn]
            (x0, y0, x1, y1), ps = bx[r["id"]]
            wx, wy = b[0] * card.sx, card.line(b[1])
            ww, wh = b[2] * card.sx, max(y1, int(math.ceil((b[1] + b[3]) * card.sy - 1e-6))) - wy
            sh, cells = np.zeros((wh, ww * len(ps)), np.uint8), {}
            for k, (q, p) in enumerate(ps.items()):
                a = g[wy:wy + wh, wx:wx + ww].copy()
                a[y0 - wy:y1 - wy, x0 - wx:x1 - wx] = p
                sh[:, k * ww:(k + 1) * ww] = a
                cells[q] = [k * ww, 0, ww, wh]
            C.save(sh, C.pal(card), os.path.join(PR, "%s-%s.png" % (r["id"], cn)))
            o["strip"][cn] = cells
            o["bytes"][cn] = size(card, bx[r["id"]][0], ps)
        recs.append(o)
    for pid, _, names, driver, often in M.loose():
        o = dict(id=pid, kind="loose", cls="FAST", driver=driver, often=often, poses=names, cards=list(CARDS), origin={}, bytes={}, strip={})
        for cn, (_, _, ls) in data.items():
            card, hole = CARDS[cn], dict(cga=4, herc=2)[cn]
            ps = ls[pid]
            sh, x, cells = np.full((max(p.shape[0] for p, _, _ in ps.values()), sum(p.shape[1] for p, _, _ in ps.values())), hole, np.uint8), 0, {}
            for q, (p, _, _) in ps.items():
                sh[:p.shape[0], x:x + p.shape[1]] = np.where(p == HOLE, hole, p)
                cells[q] = [x, 0, p.shape[1], p.shape[0]]
                x += p.shape[1]
            save_hole(sh, C.pal(card), os.path.join(PR, "%s-%s.png" % (pid, cn)))
            o["strip"][cn], o["origin"][cn] = cells, {q: [-hx, -hy] for q, (_, hx, hy) in ps.items()}
            o["solid"] = not any(HOLE in p for p, _, _ in ps.values())
            o["bytes"][cn] = sum((2 - o["solid"]) * p.shape[0] * p.shape[1] // PERB[cn] for p, _, _ in ps.values())
        recs.append(o)
    sets = {}
    for name, cn, room, own in ROOMS:
        k, lk, a, b, gone = fits(CARDS[cn], data[cn][1], data[cn][2], room, own)
        sets[name] = dict(card=cn, room=room, rows="each pose its own" if own else "whole boxes", bytes=a + b, boxes=a, loose=b, gone=gone, poses={**k, **lk})
    doc = dict(about="EIGHT WAYS' small cards: ../CARDS.md. A box's `box` is [x, y, w, h] in world pixels and lines; `cut` is [x0, y0, x1, y1] in the card's own pixels: what the poses change, whole bytes across and whole "
                     "scroll rows. `strip` says where each picture is in props/<id>-<card>.png. The first pose is the plate. A loose thing has a hole's colour, 4 on the CGA and 2 on the Hercules; its `origin` is from the picture's left "
                     "edge to its place in world pixels, always a whole byte, and from its first line to it in card lines. `sets`: what is kept in how much room.",
               herc_lines=HH, herc_scale=HY, meet={}, cga_sets=[dict(name=a, mode_3D8=b, colour_3D9=c, colours=list(d)) for a, b, c, d in C.SETS], sets=sets, perches={cn: cast.perches(CARDS[cn]) for cn in data}, props=recs)
    with open(os.path.join(C.OUT, "ew-props.json"), "w") as f:
        f.write(json.dumps(doc, separators=(",", ":")).replace('{"id"', '\n{"id"') + "\n")
    return doc


def save_hole(a, colours, path):
    im = Image.fromarray(np.ascontiguousarray(a), "P")
    im.putpalette([int(v) for v in np.array(colours).reshape(-1)] + [255, 0, 255])
    im.save(path, optimize=True, bits=4)


ROOMS = [("cga", "cga", 65535, True), ("cga-whole", "cga", 65535, False), ("herc", "herc", 102400, True), ("herc-whole", "herc", 102400, False), ("herc33", "herc", 33 * 1024, True), ("herc33-whole", "herc", 33 * 1024, False)]


def plate_sizes(card, a):
    import sys
    import zlib
    sys.path.insert(0, os.path.join(C.HERE, *[".."] * 5, "tools"))
    import os88lz
    p = packed(card, a)
    cutl = [p] if card.name == "cga" else [p[:500], p[500:]]
    return p.size, len(zlib.compress(p.tobytes(), 9)), sum(len(os88lz.compress(q.tobytes(), os88lz.LZ4)) for q in cutl)


def sheets(data):
    for cn, (g, bx, ls) in data.items():
        card = CARDS[cn]
        contact(card, g, bx, ls, os.path.join(PR, "CONTACT-%s.png" % cn))
        views(card, g, bx, ls, os.path.join(C.OUT, "ew-%s-play.png" % cn))
        a = scene(card, g, bx, ls)                         # the ball at sixteen places, down the middle of the table
        P = Pen(card, a)
        for j, (x, y) in enumerate(BALLS):
            ball(P, x, y, 0.5 + 0.9 * j)
        im = C.look(card, a[card.line(118):card.line(410)], 3 if cn == "cga" else 4)
        im.convert("P", palette=Image.ADAPTIVE, colors=4).save(os.path.join(C.OUT, "ew-%s-ball.png" % cn), optimize=True)
    g, bx, ls = data["cga"]
    a = scene(CGA, g, bx, ls, dict(eye_l="glad", eye_r="glad", mouth="grin", surf_l="white", surf_m="white", surf_r="white", swell="in3", fin_left2="rest", fin_right2="rest", fin_left3="rest", fin_right3="rest"))
    ims = [C.look(CGA, a[118:410], 1, m) for m in range(len(C.SETS))]
    o = Image.new("RGB", (len(ims) * 326 - 6, ims[0].height), (70, 70, 80))
    for k, im in enumerate(ims):
        o.paste(im, (k * 326, 0))
    o.convert("P", palette=Image.ADAPTIVE, colors=32).save(os.path.join(C.OUT, "ew-cga-sets.png"), optimize=True)
    # him, in both: the faces the page asks for
    fs = [("calm", "wry"), ("left", "wry"), ("upright", "smile"), ("downleft", "smile"), ("glad", "grin"), ("wide", "o"), ("cross", "grit"), ("sour", "flat"), ("shut", "smile"), ("up", "grin")]
    o = Image.new("RGB", (5 * 236 - 6, 4 * 170), (70, 70, 80))
    for c, (cn, (g, bx, ls)) in enumerate(data.items()):
        card = CARDS[cn]
        for k, (e, m) in enumerate(fs):
            a = scene(card, g, bx, ls, dict(eye_l="glad" if k == 8 else e, eye_r=e, mouth=m))
            im = C.look(card, a[card.line(225):card.line(225) + int(round(68 * card.sy)), 102 * card.sx:218 * card.sx], 2)
            o.paste(im, (k % 5 * 236, c * 340 + k // 5 * 170))
    o.convert("P", palette=Image.ADAPTIVE, colors=8).save(os.path.join(C.OUT, "ew-faces.png"), optimize=True)


def table(data, doc):
    """CARDS.md's tables, between their marks; the rest of it is written by hand."""
    o = ["| part | what moves it | poses | box | CGA | Hercules | how often it changes |", "|---|---|---|---|---|---|---|"]
    for r in doc["props"]:
        if r["kind"] == "loose":
            b = "loose, %d x %d" % (max(v[2] for v in r["strip"]["cga"].values()), max(v[3] for v in r["strip"]["cga"].values()))
        else:
            b = "%d, %d: %d x %d" % tuple(r["box"])
        o.append("| `%s` | %s | %s | %s | %d | %d | %s |" % (r["id"], r["driver"], " ".join(r["poses"]), b, r["bytes"]["cga"], r["bytes"]["herc"], r["often"]))
    t = {cn: sum(r["bytes"][cn] for r in doc["props"]) for cn in CARDS}
    o.append("| **all, boxes whole** | | | | **%d** | **%d** | |" % (t["cga"], t["herc"]))
    q = ["| what it is in | room | kept | boxes, loose | what goes, in this order |", "|---|---|---|---|---|"]
    for n, s in doc["sets"].items():
        q.append("| `%s`: %s, %s | %d | **%d** | %d, %d | %s |" % (n, dict(cga="CGA", herc="Hercules")[s["card"]], s["rows"], s["room"], s["bytes"], s["boxes"], s["loose"], ", ".join(s["gone"]) or "**nothing: the full set**"))
    path = os.path.join(C.HERE, "CARDS.md")
    if os.path.exists(path):
        t_ = open(path).read()
        for name, rows in (("table", o), ("sets", q)):
            a, b = "<!-- %s: scards.py writes it -->\n" % name, "<!-- end of the %s -->" % name
            i, j = t_.index(a) + len(a), t_.index(b)
            t_ = t_[:i] + "\n".join(rows) + "\n" + t_[j:]
        with open(path, "w") as f:
            f.write(t_)


def everything():
    import cast
    data = {}
    for cn, card in CARDS.items():
        g = C.plate(card)
        bx = boxes(card, g)
        m = meetings(bx)
        assert not m, "boxes that meet on %s: %r" % (cn, m)
        data[cn] = (g, bx, loose(card))
        cast.flat(card, g, data[cn][2])
        C.save(g, C.pal(card), os.path.join(C.OUT, "ew-%s-plate.png" % cn))
        print("%-4s plate %d x %d: %d bytes; zlib-9 %d; LZ4 as a table packs it %d" % ((cn, card.w, card.h) + plate_sizes(card, g)))
    doc = write(data)
    sheets(data)
    table(data, doc)
    n = len(M.PROPS)
    print("%d boxes and %d loose things; a small card may have 104 sprites, two a loose slot" % (n, len(M.loose())))
    assert n + 12 <= 104
    return doc
