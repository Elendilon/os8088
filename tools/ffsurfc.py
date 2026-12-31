"""EIGHT WAYS ON THE SMALL CARDS (docs/FLIPPER-SPEC.md 124): what tools/ffsurf.py puts in the table's file for a CGA and a Hercules
beside the two plates - the eight flippers, the 40 boxes of his cast and lamps, the eleven loose things, their places in memory.

It is all surf/cards/out/ew-props.json's and its strips' (surf/cards/CARDS.md); the numbers are apps/flipper/ffabi.inc's (FFXB_*, FFXL_*,
FFXK_*), and this refuses when the two do not say the same things in the same order.

WHERE A PICTURE IS KEPT (124.2). Of a box the plate's own is whole and of each pose only the lines it is on. No claim is added:

                 the flippers      the boxes                                   the loose pictures, their cells
  a CGA          the pose store    the pose store                              behind the picture
  a Hercules     behind the        FFXB_AFTER of them there with them; the     behind the picture's first half
                 regions grid      others behind the ball; the last behind
                                   the picture

    python3 tools/ffsurfc.py          # the bytes, a card
"""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import ffk640 as K                                 # noqa: E402
import fftable as F                                # noqa: E402

A = F.abi("ffoca.inc")
# how soon a change must be on the glass (FFJC_*). NOTHING HERE IS A MUST: a strike's images are the flippers' and the ball's, and a face
# that comes an image or two after the blow is not late to anybody (124.4)
CLASS = {"eye_l": "AMB", "eye_r": "AMB", "mouth": "AMB", "sun": "AMB", "legs": "AMB", "surf_l": "AMB", "surf_m": "AMB", "surf_r": "AMB",
         "swell": "AMB", "crab": "AMB", "bulbs_top": "AMB", "bulbs_foot": "AMB"}
BITS = {"cga": 2, "herc": 1}
# a slot's cell, bytes a line and lines: two places of its thing that can be told as one change. More than it holds: the plate is put
# back and the thing drawn anew, which is right as well and is two boxes to write
# (a STAMP has no cell: it is shown from its picture. The shoal is a box at each side, and its slot is empty: 126.14)
CELL = {"cga": ((0, 0),) * 5 + ((7, 16), (9, 28)), "herc": ((0, 0),) * 5 + ((7, 24), (9, 42))}
SLOT = ((),) * 5 + (("bottle",), ("crest", "spray", "drop", "flat"))
_P = {}


def from_img(card):
    """The first sprite whose poses lie behind the picture: a CGA has room for all in its pose store."""
    return A["FFXB_IMG"] if card == "herc" else A["FFXB_N"]


def names(prefix):
    """The ABI's names of a kind in their order: [(lower case, number)]."""
    return sorted(((n[len(prefix):].lower(), v) for n, v in A.items() if n.startswith(prefix)), key=lambda q: q[1])


def order(S):
    """The boxes' ids, FFXB_*'s order."""
    if "order" not in _P:
        num = {n: v for n, v in names("FFXB_") if n not in ("after", "img", "n")}
        out = {}
        for r in S.cards()[0]["props"]:
            i = r["id"]
            if r["kind"] == "box" and not i.startswith("fin_"):
                base = i.rstrip("0123456789")
                out[num[i] if i in num else num[base + "0"] + int(i[len(base):])] = i
        assert sorted(out) == list(range(S.NFL, A["FFXB_N"])), "FFXB_* and ew-props.json's boxes are not the same ones"
        _P["order"] = [out[k] for k in range(S.NFL, A["FFXB_N"])]
    return _P["order"]


def posed(S, card, rid):
    """[a box's poses, whole pictures of the table]."""
    r, plate, s = S.cards()[1][rid], S.card_fins(card)[0], 2 if card == "herc" else 1
    strip = S.card_picture("props/%s-%s.png" % (rid, card))
    x0, y0 = r["box"][0] * s, int(r["box"][1] * (1.56 if card == "herc" else 1) + 1e-6)
    out = []
    for p in r["poses"]:
        x, y, w, h = r["strip"][card][p]
        out.append(plate.copy())
        out[-1][y0:y0 + h, x0:x0 + w] = strip[y:y + h, x:x + w]
    assert (out[0] == plate).all(), "%s's first pose is not the %s's plate" % (rid, card)
    return out


def own(f, plate, band):
    """The lines each pose is kept on: a pair a pose, (the box's height, 0) where it is the plate."""
    rows = []
    for p, (a, b) in zip(f["data"], f["rows"]):
        rows.append((f["h"], 0) if p == plate else (a & ~7, min(f["h"], b + 7 & ~7)) if band else (a, b))
    return rows


def sprites(S, card):
    """The eight flippers, the boxes, two a loose thing."""
    if card not in _P:
        plate, fins = S.card_fins(card)
        out = [dict(K.boxed(card, p, plate), drv=("FLIP", i), cls="MUST", name=S.FINS[i][0]) for i, p in enumerate(fins)]
        for rid in order(S):
            out.append(dict(K.boxed(card, posed(S, card, rid), plate), drv=("EVENT", 0), cls=CLASS.get(rid, "SLOW"), name=rid))
        per = K.PERB[card]
        for f in out[:S.NFL]:                      # (A FLIPPER'S BOX BEGINS WHERE A ROW OF THE RING DOES, so that a pose's own rows do: ffpcode.inc
            d = f["y"] % {"cga": 2, "herc": 4}[card]                        # runs whole rows of them)
            more = [bytes(v) for v in plate[f["y"] - d:f["y"], f["x"] * per:(f["x"] + f["w"]) * per]]
            f.update(y=f["y"] - d, h=f["h"] + d, data=[more + list(q) for q in f["data"]], rows=[(a + d, b + d) if b > a else (a, b) for a, b in f["rows"]])
        for i, f in enumerate(out):
            f["plate"] = [bytes(v) for v in plate[f["y"]:f["y"] + f["h"], f["x"] * per:(f["x"] + f["w"]) * per]]
            f["own"] = own(f, f["plate"], i < S.NFL)
            for g in out[:i]:
                assert not (f["x"] < g["x"] + g["w"] and g["x"] < f["x"] + f["w"] and f["y"] < g["y"] + g["h"] and g["y"] < f["y"] + f["h"]), \
                    "%s and %s meet on the %s" % (f["name"], g["name"], card)
        _P[card] = out + [dict(loose=1, x=0, y=0, w=1, h=1, rows=[(0, 1)], drv=("EVENT", 0), cls="MUST")] * (2 * A["FFXL_N"])
    return _P[card]


def kept(f):
    """-> (its rows in the store: the plate's box, then each pose's own; for each pose the line in the store of the first of those, less
    its line in the box)."""
    rows, at = list(f["plate"]), []
    for p, (a, b) in zip(f["data"], f["own"]):
        at.append(len(rows) - a & 0xFFFF if b > a else 0)
        rows += p[a:b] if b > a else []
    return rows, at


def loose_pics(S, card):
    """Every loose picture, FFXK_*'s order: (its pixels, from its left edge to its place in world pixels, from its first line to it in the
    card's, the value of a hole). A STAMP has none in it."""
    if ("loose", card) not in _P:
        out, num = [], dict(names("FFXK_"))
        for r in S.cards()[0]["props"]:
            if r["kind"] == "loose":
                assert num[r["id"]] == len(out), "FFXK_%s" % r["id"].upper()
                strip = S.card_picture("props/%s-%s.png" % (r["id"], card))
                for p in r["poses"]:
                    x, y, w, h = r["strip"][card][p]
                    ox, oy = r["origin"][card][p]
                    out.append((strip[y:y + h, x:x + w], ox, oy, {"cga": 4, "herc": 2}[card]))
        assert len(out) == num["n"]
        _P["loose", card] = out
    return _P["loose", card]


def store(S, card):
    """-> ({"pose": bytes, "map": bytes behind the regions, "img": bytes behind the picture}, [where a sprite's begin in its own part],
    [a loose picture's], [a cell's], {part: its boxes, for the file})."""
    if ("store", card) in _P:
        return _P["store", card]
    bits, per = BITS[card], K.PERB[card]
    part = dict(pose=bytearray(), map=bytearray(), img=bytearray())
    boxes, at = dict(pose=[], map=[], img=[]), []
    for i, f in enumerate(sprites(S, card)[:A["FFXB_N"]]):
        k = "img" if i >= from_img(card) else "map" if card == "herc" and i < A["FFXB_AFTER"] else "pose"
        rows, _ = kept(f)
        at.append(len(part[k]))
        part[k] += F.pack_rows(rows, bits)
        boxes[k].append((f["w"], len(rows), 1))
    pics, cells, num = [], [], dict(names("FFXK_"))
    for px, _, _, hole in loose_pics(S, card):
        pics.append(len(part["img"]))
        full = (1 << bits) - 1
        if (px == hole).any():
            part["img"] += F.pack_rows([[full if v == hole else 0 for v in r] for r in px.tolist()], bits)
        part["img"] += F.pack_rows([[0 if v == hole else v for v in r] for r in px.tolist()], bits)
        boxes["img"].append((px.shape[1] // per, px.shape[0], 1 + bool((px == hole).any())))
    for (w, h), ids in zip(CELL[card], SLOT):
        for rid in ids:
            for px, *_ in loose_pics(S, card)[num[rid]:num[rid] + len(S.cards()[1][rid]["poses"])]:
                assert px.shape[1] // per <= w and px.shape[0] <= h, "%s does not fit its slot's cell" % rid
        cells.append(len(part["img"]))
        part["img"] += bytes(w * h)
    boxes["img"].append((0, sum(w * h for w, h in CELL[card]), 1))
    _P["store", card] = {k: bytes(v) for k, v in part.items()}, at, pics, cells, boxes
    return _P["store", card]


def perches(S):
    """The gulls' twelve places, which ffocx.inc's code has too: these cards' are where the art's sky is flat."""
    c, h = (S.cards()[0]["perches"][k] for k in ("cga", "herc"))
    want = [(x, 0x80 * g, y, h[k][2]) for k, (x, g, y) in enumerate(c)]
    rows = [tuple(int(v, 0) for v in r.split("FFOXP")[1].split(",")) for r in (ROOT / "apps/flipper/ffocx.inc").read_text().splitlines() if r.strip().startswith("FFOXP")]
    assert rows == want, "ffocx.inc's ffox_perches should be:\n%s" % "\n".join("    FFOXP %d, %d, %d, %d" % q for q in want)


def lane(S):
    """The diver's: he is drawn no higher than where the two flippers by the board end, so that no stroke meets him, and ffocx.inc's code has his height."""
    src = (ROOT / "apps/flipper/ffocx.inc").read_text()
    for card, h in (("cga", ""), ("herc", "H")):
        tall, top = (int(src.split("FFOX_" + n + h + " ")[1].split("equ")[1].split()[0]) for n in ("DTALL", "DTOP"))
        at = A["FFXK_DIVER"]
        his = loose_pics(S, card)[at:at + 10]
        ends = [f["y"] + f["h"] for f in sprites(S, card)[:S.NFL] if f["y"] < top]
        assert tall == max(max(hy, px.shape[0] - hy) for px, _, hy, _ in his), "FFOX_DTALL%s: he is another height" % h
        assert max(ends) + max(hy for _, _, hy, _ in his) == top, "FFOX_DTOP%s: a flipper ends at %d" % (h, max(ends))
        assert all(f["y"] > top + 80 for f in sprites(S, card)[:S.NFL] if f["y"] >= top), "a flipper is in his lane"


def flip_chunk(S, card, behind):
    """FFC_FLIP (FLIPPER-SPEC 13, 80, 81, 124.2). behind: where in its segment what is behind the picture begins."""
    perches(S)
    lane(S)
    fl = sprites(S, card)
    _, at, pics, cells, _ = store(S, card)
    b = bytearray(A["FFJ_FLIP"] + len(fl) * A["FFJF_SIZE"])
    rows = {}                                      # (the same words and lines: once)
    for i, f in enumerate(fl):
        if "loose" in f:
            r, src, n = b"\0\1", 0, 0
        else:
            own_ = kept(f)[1]
            r = struct.pack("<%dH" % len(own_), *own_[::-1]) + bytes(v for p in f["own"] for v in p)
            n = 2 * len(own_)
            src = at[i] + (behind if i >= from_img(card) else 80 * (S.LINES // 4) if card == "herc" and i < A["FFXB_AFTER"] else 0)
        if r not in rows:
            rows[r] = len(b)
            b += r
        struct.pack_into("<HHHHHH", b, A["FFJ_FLIP"] + i * A["FFJF_SIZE"], f["x"], f["y"], f["w"], f["h"], src, rows[r] + n)
    struct.pack_into("<HHHHH", b, 0, S.NPOSE, 0, len(fl), 0, 1)
    bk = len(b)
    struct.pack_into("<H", b, A["FFJ_FLS"], bk)
    b += bytes(A["FFBK_SIZE"])
    b[bk + A["FFBK_N"]] = S.NFL
    b[bk + A["FFBK_IMGN"]] = from_img(card)
    b[bk + A["FFBK_SEG"]] = 1 + A["FFXB_AFTER"] - S.NFL if card == "herc" else 0
    b[bk + A["FFBK_HOW"]] = A["FFBS_OWN"] | A["FFBS_IMG"] | A["FFBS_HIDE"]
    if card == "cga":                              # (its moods: 3D8h and 3D9h each, ffocp.inc ffo_mood's order)
        struct.pack_into("<H", b, bk + A["FFBK_PAL"], len(b))
        b += b"".join(bytes([c["mode_3D8"], c["colour_3D9"]]) for c in S.cards()[0]["cga_sets"])
    struct.pack_into("<H", b, bk + A["FFBK_LOOSE"], len(b))
    b += struct.pack("<HBBH", A["FFXB_N"], A["FFXL_N"], len(pics), len(b) + A["FFLO_SLOTS"] + A["FFXL_N"] * A["FFLS_SIZE"])
    for (w, h), c in zip(CELL[card], cells):
        b += struct.pack("<BBHHH", w, h, c + behind, 0, 0)
    for (px, hx, hy, hole), p in zip(loose_pics(S, card), pics):
        b += struct.pack("<BBbbH", px.shape[1] // K.PERB[card] | (0 if (px == hole).any() else A["FFLP_SOLID"] | A["FFLP_RIGHT"] * (hx > 20)), px.shape[0], hx, hy, p + behind)
    struct.pack_into("<H", b, A["FFJ_DRV"], len(b))
    for f in fl:
        b += bytes([A["FFJK_" + f["drv"][0]], f["drv"][1], 0, 0, A["FFJC_" + f["cls"]], 0])
    struct.pack_into("<H", b, A["FFJ_PAIR"], len(b))
    b += bytes(2)                                  # (none meets another)
    assert len(b) <= A["FFJ_BYTES"], "FFC_FLIP is %d bytes" % len(b)
    return bytes(b)


def said(S, card, behind):
    part = store(S, card)[0]
    fl = sprites(S, card)[:A["FFXB_N"]]
    return "%s: %d sprites and %d loose pictures; the pose store %d bytes, %d behind the regions, %d behind the picture (%d with it); each pose whole they were %d more" % (
        card, A["FFXB_N"], A["FFXK_N"], len(part["pose"]), len(part["map"]), len(part["img"]), behind + len(part["img"]),
        sum(len(f["data"]) * f["w"] * f["h"] for f in fl) - sum(len(kept(f)[0]) * f["w"] for f in fl))


if __name__ == "__main__":
    import ffsurf
    for c_, n_ in (("cga", 51200), ("herc", 45760)):
        print("ffsurfc: " + said(ffsurf, c_, n_))
        print("ffsurfc: its FFC_FLIP is %d bytes" % len(flip_chunk(ffsurf, c_, n_)))
