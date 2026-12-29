#!/usr/bin/env python3
"""EIGHT WAYS, the small cards' trial art: every character's poses for a CGA and a Hercules, what each change takes, and a page to play with.

    python3 docs/plans/floppy-flipper/surf/trial-small/small.py      # half a minute -> out/page.html, out/poses-<card>.png, out/moments-<card>.png, out/changes.json

cast.py has who is drawn again; ../cards/ the plate, the pens and the rest. tapes.json is what every image of two played games had over (tests/flipper/ffspare.py --read --tapes), and timed.json the
dearest changes as they were timed on the emulated machines (ffspare.py --spans, which reads out/changes.json); PRICE is made of them.

HOW A CHANGE IS WRITTEN: of a box, on each line that differs, from the first byte that does to the last, in words, out of the pose as it is kept whole. Of a stamp, the whole of it. All in one image."""
import base64
import json
import multiprocessing as mp
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
sys.path[:0] = [HERE]
import cast as K                       # noqa: E402
import sbuild as B                     # noqa: E402
import scards as C                     # noqa: E402
import sprops as M                     # noqa: E402
from spen import *                     # noqa: E402,F401,F403
from PIL import Image, ImageDraw       # noqa: E402

PRICE = dict(cga=(1500, 129, 18.0), herc=(1500, 123, 19.3))    # clocks: a line and a byte, fitted to 53 changes timed on each card (timed.json: within 2%); 1500 more for a change to be got ready is a guess
BUDGET = dict(cga=dict(answer=16, great=26, move=10), herc=dict(answer=20, great=32, move=14))
FACE = {  # his two eyes and his mouth, by how he takes it
    "calm": ("calm", "calm", "wry"), "left": ("left", "left", "wry"), "right": ("right", "right", "wry"), "up": ("up", "up", "wry"), "upleft": ("upleft", "upleft", "smile"), "upright": ("upright", "upright", "smile"),
    "downleft": ("downleft", "downleft", "wry"), "downright": ("downright", "downright", "wry"), "blink": ("shut", "shut", "wry"), "wink": ("shut", "right", "grin"), "sour": ("sour", "sour", "flat"),
    "shock": ("wide", "wide", "o"), "glad": ("glad", "glad", "grin"), "grit": ("cross", "cross", "grit"), "grin": ("up", "up", "grin")}
WHO = [("Ocho", ["face"]), ("the pelican", ["pelican"]), ("the gulls", ["gull"]), ("a gull's present", ["splat"]), ("the boy", ["boy"]), ("his feet", ["legs"]), ("the diver", ["diver"]), ("under the board", ["peek"]),
       ("the clam", ["clam"]), ("the moray", ["moray"]), ("the shoal", ["shoal_l"]), ("the wreck", ["boatfin"]), ("the whale", ["eye"]), ("his spout", ["spout"]), ("the gondola", ["car"]), ("a wave", ["swell"]), ("the sun", ["sun"])]
STAMPY = -7                            # a stamp's first line from a gull's place
SHUT = dict(sun=1)


def spans(card, a, b):
    """What differs: [(line, first byte, bytes)]"""
    n, out = PERB[card.name], []
    for j, r in enumerate(a != b):
        x = np.nonzero(r)[0]
        if len(x):
            out.append((j, int(x[0]) // n, int(x[-1]) // n - int(x[0]) // n + 1))
    return out


def cost(card, runs):
    """runs: a list of boxes' spans, all of them one change"""
    c, l_, b = PRICE[card.name]
    return c + sum(l_ + b * (n + n % 2) for r in runs for _, _, n in r)


def places(card):
    """The model's twelve places round the cloud, where the card can have them: a whole byte, a line with the sky's tone in step; clear of every box and off no tone but the sky's."""
    pts = K.C.L["gulls"]["places"]

    def at(x, y):                                          # (x, y: where a stamp begins, world pixels; not over what the top pair of fins can write)
        x = min(200 if y < 100 else 196, max(112 if y < 128 else 0, int(round(x / 4)) * 4))
        return x * card.sx, card.line(y) // 2 * 2
    P = [at(x - 12, y + STAMPY) for x, y in pts]
    mid = [at((ax + bx) / 2 - 12, (ay + by) / 2 + STAMPY) for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1])]
    return P, mid


def lane(card):
    """The diver's places: four pixels a move, on a line of his own, there and back."""
    pts = [m for m in K.C.L["movers"] if m[0] == "diver"][0][3]
    o = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:] + pts[:1]):
        a, b, s = round(ax / 4), round(bx / 4), 1 if bx > ax else -1
        for q in range(a, b, s):
            if q == a and o and o[-1][2] != "rl"[s < 0]:   # (he turns round where he is)
                continue
            o.append((q * 4 * card.sx, card.line(ay + (by - ay) * (q - a) / (b - a)), "r" if s > 0 else "l"))
    o, m = o[1:], ROWL[card.name]
    for k in range(1, len(o)):                             # (no more lines in a move than a stamp has round him)
        x, y, d = o[k]
        o[k] = x, min(o[k - 1][1] + m, max(o[k - 1][1] - m, y)), d
    return o


def one(cn):
    """All of a card."""
    card = C.CARDS[cn]
    K.records()
    g = C.plate(card)
    bx = B.boxes(card, g)
    n = PERB[cn]
    # stamps: the gulls
    P, mid = places(card)
    st = {}
    st["gull"] = {q + d: K.gull(card, q, d == "l") for d in "rl" for q in ("up", "level", "down", "hit")}
    h, w = st["gull"]["upr"].shape
    ink = np.where(np.zeros((h, w), bool), 0, 1 if cn == "cga" else pattern("stag", *np.meshgrid(np.arange(w), np.arange(h)))).astype(np.uint8)
    st["gull"]["off"] = ink
    wrote = {}                                             # (what a change of a box may write)
    for k, (b, ps) in bx.items():
        wrote[k] = np.zeros(g.shape, bool)
        q = list(ps.values())
        for i, a in enumerate(q):
            for c in q[i + 1:]:
                for j, f, z in spans(card, a, c):
                    wrote[k][b[1] + j, b[0] + f * n:b[0] + (f + z) * n] = True
    for a, c in B.meetings(bx):
        both = wrote[a] & wrote[c]
        assert not both.any(), "%s: %s and %s write the same %d pixels" % (cn, a, c, both.sum())
    for x, y in P + mid:
        bad = (g[y:y + h, x:x + w] != ink).sum()
        assert not bad, "%s: the sky is not flat at %d, %d: %d" % (cn, x // card.sx, y / card.sy, bad)
        for k in bx:
            assert not wrote[k][y:y + h, x:x + w].any(), "%s: a gull at %d, %d is in the way of %s" % (cn, x // card.sx, y / card.sy, k)
    # the diver
    raw = {}
    for q in ("l0", "l1", "l0x", "l1x", "r0", "r1", "r0x", "r1x", "hitl", "hitr"):
        p = Pen(card)
        K.diver(p, q)
        raw[q] = p.buf
    on = np.any([v != HOLE for v in raw.values()], 0)
    ys = np.nonzero(on)[0]
    y0, y1, m, ox = int(ys.min()) - ROWL[cn], int(ys.max()) + 1 + ROWL[cn], 4 * card.sx, {}
    st["diver"] = {}
    for d in "lr":                                         # black round him only where he comes from
        q = {k: v for k, v in raw.items() if d in k.replace("hit", "")}
        xs = np.nonzero(np.any([v != HOLE for v in q.values()], 0))[1]
        x0, x1 = int(xs.min()) // m * m, -(-(int(xs.max()) + 1) // m) * m
        x0, x1 = (x0, x1 + m) if d == "l" else (x0 - m, x1)
        ox[d] = x0 - 64 * card.sx
        st["diver"].update({k: np.where(v == HOLE, 0, v)[y0:y1, x0:x1] for k, v in q.items()})
    print("%s: the diver is %d bytes by %d lines" % (cn, (x1 - x0) // n, y1 - y0))
    oy = y0 - card.line(64)
    way = [(x + ox[d], y + oy, d) for x, y, d in lane(card)]
    for (x, y, d), (u, v, e) in zip(way, way[1:] + way[:1]):
        assert not g[y:y1 - y0 + y, x:x + x1 - x0].any(), "%s: the lane is not black at %d, %d" % (cn, x // card.sx, y / card.sy)
        for k in "01":                                     # what of the last picture is not covered by the next one
            a, c = np.zeros((2, 400, 700), np.uint8)
            a[50 + y - v:50 + y - v + y1 - y0, 50 + x - u:50 + x - u + x1 - x0] = st["diver"][d + k]
            c[50:50 + y1 - y0, 50:50 + x1 - x0] = 1
            assert d != e or not (a[c == 0]).any(), "%s: a move of the diver leaves something: %s to %s" % (cn, (x, y, d), (u, v, e))
    # prices
    cost_ = {}
    changes = {}
    for k, (b, ps) in bx.items():
        cost_[k] = {}
        for a in ps:
            for c in ps:
                if a != c:
                    cost_[k][a + ">" + c] = round(cost(card, [spans(card, ps[a], ps[c])]))
        q = list(ps)
        a, c = max(((a, c) for a in q for c in q if a != c), key=lambda v: cost_[k][v[0] + ">" + v[1]])
        changes["%s:%s>%s" % (k, a, c)] = [(b[1], b[0] // n, (b[2] - b[0]) // n, spans(card, ps[a], ps[c]))]
    face = {}
    for a in FACE:
        for c in FACE:
            if a != c:
                rs = [(b[1], b[0] // n, (b[2] - b[0]) // n, spans(card, bx[i][1][p], bx[i][1][q])) for i, p, q in zip(("eye_l", "eye_r", "mouth"), FACE[a], FACE[c]) for b in (bx[i][0],)]
                face[a + ">" + c] = round(cost(card, [r[3] for r in rs]))
                if (a, c) in (("calm", "shock"), ("calm", "sour"), ("left", "right"), ("shock", "glad"), ("calm", "blink")):
                    changes["face:%s>%s" % (a, c)] = rs
    cost_["face"] = face
    whole = lambda a, y, x: (y, x // n, a.shape[1] // n, [(j, 0, a.shape[1] // n) for j in range(a.shape[0])])      # noqa: E731
    gx, gy = P[0]
    cost_["gull"] = {"hop": round(cost(card, [whole(ink, 0, 0)[3]] * 2)), "flap": round(max(cost(card, [spans(card, st["gull"][a + "r"], st["gull"][b + "r"])]) for a in ("up", "level", "down") for b in ("up", "level", "down") if a != b)),
                     "hit": round(cost(card, [spans(card, st["gull"]["levelr"], st["gull"]["hitr"])]))}
    changes["gull:hop"] = [whole(ink, gy, gx), whole(ink, gy, P[1][0])]
    d = st["diver"]["l0"]
    cost_["diver"] = {"move": round(cost(card, [whole(d, 0, 0)[3]])), "turn": round(cost(card, [whole(d, 0, 0)[3]] * 2))}      # (at an end of his lane: black where he was, then he)
    changes["diver:move"] = [whole(d, way[0][1], way[0][0])]
    # a ball, turned eight ways, and two displays' pages
    balls = []
    for k in range(8):
        p = Pen(card)
        B.ball(p, 64, 64, 2 * math.pi * k / 8)
        balls.append(p.buf[card.line(64) - int(8 * card.sy):card.line(64) + int(8 * card.sy) + 1, (64 - 9) * card.sx:(64 + 10) * card.sx])
    pages = {}
    for k, (l1, l2) in dict(play=("BALL 1", "043,250"), fin=("A FIN", "2 OF 8"), out=("MIND THE", "BIRDS")).items():
        p = Pen(card, np.zeros((card.h, card.w), np.uint8))
        for t, y, c in ((l1, 5, 1), (l2, 26, 3)):
            p.text(64, y, t, c, 1, font="big", sc=2, centre=True)
        pages[k] = p.buf[:card.line(48), :128 * card.sx]
    return cn, dict(g=g, bx=bx, st=st, P=P, mid=mid, way=way, cost=cost_, changes=changes, balls=balls, pages=pages, ink=ink)


# ------------------------------------------------------------------------------------- what is written
b64 = lambda a: base64.b64encode(np.asarray(a, np.uint8).tobytes()).decode()          # noqa: E731


def pk(card, a):
    return b64(B.packed(card, a))


def data(cn, r, timed):
    card = C.CARDS[cn]
    dx = [(x, y) for x, y in C.L["displays"]]
    off = [abs(sum(cost(card, [q[3]]) - PRICE[cn][0] for q in r["changes"][k] if q[3]) / v - 1) for k, v in timed.items() if k in r["changes"]]
    k = max(off) if off else None
    cs = {w: {q: round(v / 100) / 10 for q, v in c.items()} for w, c in r["cost"].items()}
    return dict(w=card.w, h=card.h, sx=card.sx, sy=card.sy, view=192 if cn == "cga" else 312, plate=pk(card, r["g"]), boxes={i: dict(x=b[0], y=b[1], w=b[2] - b[0], h=b[3] - b[1], p={q: pk(card, a) for q, a in ps.items()}) for i, (b, ps) in r["bx"].items()},
                stamps={i: dict(w=ps[next(iter(ps))].shape[1], h=ps[next(iter(ps))].shape[0], p={q: pk(card, a) for q, a in ps.items()}) for i, ps in r["st"].items()}, places=r["P"], mid=r["mid"], way=r["way"], cost=cs,
                ball=dict(w=r["balls"][0].shape[1], h=r["balls"][0].shape[0], p=[b64(a) for a in r["balls"]]), pages={k_: pk(card, a) for k_, a in r["pages"].items()}, disp=[(x * card.sx, card.line(y), 128 * card.sx, card.line(48)) for x, y in dx],
                budget=BUDGET[cn]), k


SETS = {"day": (1, 11, 12, 15), "wave": (9, 11, 12, 15), "sunset": (5, 11, 12, 15), "beat": (5, 11, 13, 15), "beat0": (1, 11, 13, 15), "dim": (1, 3, 4, 7), "over": (1, 3, 4, 7)}
# (an EGA has the sixteen colours for each of the four: his skin alone can go, and with it the cliff's and the paint's red)
EGASETS = dict(SETS, beat=(5, 11, 13, 15), beat0=(1, 14, 13, 15), sunset=(5, 14, 12, 15), dim=(1, 11, 7, 15))


def show(card, a, z=3, mood="day"):
    p = np.array([C.CGA_RGB[c] for c in SETS[mood]] if card.name == "cga" else [(0, 0, 0), (255, 255, 255)], np.uint8)
    return Image.fromarray(p[a]).resize((a.shape[1] // card.sx * z, int(round(a.shape[0] / card.sy * A * z))), 0)


def sheet(cn, r):
    """Every character's poses, three screen pixels a world pixel, with the plate round them."""
    card, W_ = C.CARDS[cn], 1560
    rows = []
    for name, ids in WHO:
        k = ids[0]
        ts = []
        if k == "face":
            b = [r["bx"][i] for i in ("eye_l", "eye_r", "mouth")]
            y0, y1, x0, x1 = min(q[0][1] for q in b) - 3, max(q[0][3] for q in b) + 3, 108 * card.sx, 212 * card.sx
            for f, ps in FACE.items():
                a = r["g"].copy()
                for (bb, pp), q in zip(b, ps):
                    a[bb[1]:bb[3], bb[0]:bb[2]] = pp[q]
                c = r["cost"]["face"].get("calm>" + f)
                ts.append((a[y0:y1, x0:x1], f, c))
        elif k in r["st"]:
            for q, a in r["st"][k].items():
                if q == "off" or k == "gull" and q[-1] == "l" and q != "upl":
                    continue
                ts.append((np.pad(a, 3, constant_values=0) if k == "diver" else a, q, r["cost"][k].get({"hitr": "hit", "upr": "hop", "upl": "hop"}.get(q, "flap") if k == "gull" else "move")))
        else:
            b, ps = r["bx"][k]
            m = 6 * card.sx
            for q, a in ps.items():
                t = r["g"].copy()
                t[b[1]:b[3], b[0]:b[2]] = a
                ts.append((t[max(0, b[1] - 5):b[3] + 5, max(0, b[0] - m):b[2] + m], q, r["cost"][k].get(next(iter(ps)) + ">" + q)))
        rows.append((name, ts))
    im, d, y = Image.new("RGB", (W_, 6000), (38, 38, 44)), None, 6
    d = ImageDraw.Draw(im)
    for name, ts in rows:
        d.text((8, y), name, fill=(255, 220, 120))
        y += 14
        x, hh = 8, 0
        for a, q, c in ts:
            t = show(card, a)
            if x + t.width > W_ - 8:
                x, y, hh = 8, y + hh + 18, 0
            im.paste(t, (x, y))
            d.text((x, y + t.height + 1), q + ("  %.1fk" % (c / 1000) if c else "  (stands)"), fill=(230, 230, 230))
            x, hh = x + t.width + 8, max(hh, t.height)
        y += hh + 24
    im.crop((0, 0, W_, y)).save(os.path.join(OUT, "poses-%s.png" % cn), optimize=True)


MOMENTS = [  # name, camera line, poses, face, gulls [(place, picture)], diver (step, picture), balls, page, mood
    ("He breathes in, and Ocho watches", 66, dict(pelican="puff3"), "upleft", [(1, "upr"), (5, "downl"), (9, "levell")], None, [], "play", "day"),
    ("A gull is struck", 70, dict(), "grin", [(2, "levelr"), (6, "hitl"), (10, "upr")], None, [(176, 150)], "play", "day"),
    ("What it let go", 108, dict(splat="run", boy="cheer"), "sour", [(3, "downr"), (7, "upl"), (11, "levelr")], None, [(222, 262)], "out", "sunset"),
    ("The boy has one, the pelican is thrown at", 88, dict(boy="fed", pelican="flinch", legs="twob"), "glad", [(0, "levelr"), (4, "upr"), (8, "downl")], None, [(70, 180)], "fin", "day"),
    ("Under the board", 300, dict(peek="r", shoal_l="a", **{"fin_right": "up2"}), "calm", [], (20, "r1"), [(236, 296)], "play", "day"),
    ("Below: the clam shuts, the moray is hit, he blows", 448, dict(clam="shut", moray="hit", eye="e2", spout="full", boatfin="glint"), "calm", [], None, [(246, 520)], "fin", "wave")]


def scene(card, r, mo):
    name, cam, poses, face, gulls, dv, balls, page, mood = mo
    a = r["g"].copy()
    poses = dict(poses, **dict(zip(("eye_l", "eye_r", "mouth"), FACE[face])))
    for k, q in poses.items():
        b, ps = r["bx"][k]
        a[b[1]:b[3], b[0]:b[2]] = ps[q]
    for p, q in gulls:
        x, y = r["P"][p]
        s = r["st"]["gull"][q]
        a[y:y + s.shape[0], x:x + s.shape[1]] = s
    if dv:
        x, y, _ = r["way"][dv[0]]
        s = r["st"]["diver"][dv[1]]
        a[y:y + s.shape[0], x:x + s.shape[1]] = s
    for x, y in C.L["displays"]:
        s = r["pages"][page]
        a[card.line(y):card.line(y) + s.shape[0], x * card.sx:x * card.sx + s.shape[1]] = s
    P = Pen(card, a)
    for b in balls:
        B.ball(P, *b)
    v = 192 if card.name == "cga" else 312
    y = card.line(cam)
    return show(card, a[y:y + v], 2, mood)


def moments(cn, r):
    card = C.CARDS[cn]
    ts = [(m[0], scene(card, r, m)) for m in MOMENTS]
    w, h = ts[0][1].width, max(t.height for _, t in ts)
    im = Image.new("RGB", (3 * w + 32, 2 * (h + 26) + 8), (38, 38, 44))
    d = ImageDraw.Draw(im)
    for i, (n, t) in enumerate(ts):
        x, y = 8 + i % 3 * (w + 8), 8 + i // 3 * (h + 26)
        im.paste(t, (x, y))
        d.text((x, y + t.height + 3), n, fill=(235, 235, 235))
    im.save(os.path.join(OUT, "moments-%s.png" % cn), optimize=True)


def main():
    t0 = time.time()
    os.makedirs(OUT, exist_ok=True)
    with mp.Pool(2) as p:
        R = dict(p.map(one, ["cga", "herc"], chunksize=1))
    json.dump({cn: r["changes"] for cn, r in R.items()}, open(os.path.join(OUT, "changes.json"), "w"))
    f = os.path.join(HERE, "timed.json")
    T = json.load(open(f)) if os.path.exists(f) else {}
    J = dict(tapes=json.load(open(os.path.join(HERE, "tapes.json"))), faces=FACE, sets=SETS, egasets=EGASETS, rgb=C.CGA_RGB, cards={})
    for cn, r in R.items():
        J["cards"][cn], k = data(cn, r, T.get(cn, {}))
        card = C.CARDS[cn]
        n = PERB[cn]
        kept = {i: sum(a.size // n for a in ps.values()) for i, (_, ps) in r["bx"].items()}
        mine = ("pelican", "eye_l", "eye_r", "mouth", "boy", "legs", "clam", "moray", "peek", "splat", "spout", "eye", "shoal_l", "shoal_r")
        stamps = {i: sum(a.size // n for a in ps.values()) for i, ps in r["st"].items()}
        own = sum(B.priced(card, v, list(v[1]), True) for v in r["bx"].values()) + sum(stamps.values())
        print("%s: kept by each pose's own rows, stamps too, %d bytes (the pictures there are now: %s)" % (cn, own, dict(cga="59446 of 65535", herc="95528 of 102400")[cn]))
        print("%s: %d boxes %d bytes whole (%s); stamps %s; the farthest a sum is off what was timed: %s" % (cn, len(kept), sum(kept.values()), ", ".join("%s %d" % (i, kept[i]) for i in mine), stamps, "%.1f%%" % (100 * k) if k is not None else "nothing was"))
        for w, c in J["cards"][cn]["cost"].items():
            if w[:3] == "fin" or w[:6] == "breath":
                continue
            q, v = max(c.items(), key=lambda z: z[1])
            first = list(r["bx"][w][1])[0] if w in r["bx"] else "calm"
            fr = [x for a, x in c.items() if a.startswith(first + ">")]
            print("   %-10s dearest %5.1fk  %-16s%s" % (w, v, q, "  from %s: %.1f to %.1f" % (first, min(fr), max(fr)) if fr else ""))
        sheet(cn, r)
        moments(cn, r)
    page = open(os.path.join(HERE, "page.src.html")).read().replace("/*DATA*/null", json.dumps(J, separators=(",", ":")))
    open(os.path.join(OUT, "page.html"), "w").write(page)
    print("out/page.html %dKB, in %.0f s" % (len(page) // 1024, time.time() - t0))


if __name__ == "__main__":
    main()
