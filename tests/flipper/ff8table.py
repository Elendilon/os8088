#!/usr/bin/env python3
"""Build the EIGHT-FLIPPER TEST TABLE's file (FLIPPER-SPEC 119.6): python3 tests/flipper/ff8table.py --build DIR -o DIR/EIGHT.FFT [--report]

EIGHT WAYS' map, its flippers and, on the VGA, its plate as painted, with a step that stands in (ff8fins.asm; the model is
ff8sim.py). It is a description for tools/fftable.py on tools/ffesc.py's terms, over ESCAPEMENT's: the ball, the small cards'
pictures, the sound and the window's are ESCAPEMENT's, for the file must have some. IT IS PLAYED ON THE VGA ALONE:
its physics runs on every card, its picture is made for that one.
"""
import base64
import json
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
import fftable as F                                                  # noqa: E402
import ffesc as E                                                    # noqa: E402
import fffins as N                                                   # noqa: E402

A = F.abi("../../tests/flipper/ff8fins.inc")
LINES, NFL, TURNS, MOST, NPOSE = 640, 8, 4, 6, 5
SURF = ROOT / "docs/plans/floppy-flipper/surf"
FINS = [("left", ("a2", "a1", "0", "1", "2")), ("right", ("a2", "a1", "0", "1", "2")), ("left2", ("0", "1", "2")), ("right2", ("0", "1", "2")),
        ("left3", ("0", "1", "2")), ("right3", ("0", "1", "2")), ("left4", ("0", "a1", "a2")), ("right4", ("0", "a1", "a2"))]
_P = {}


def model():
    """(ff8sim, its table). It imports sim/'s module `fftable`, whose name is ours: sim/'s stands in while it loads (ffesc.esim_)."""
    if "sim" not in _P:
        ours, path = sys.modules.pop("fftable"), list(sys.path)
        try:
            sys.path.insert(0, str(F.PLAN / "sim"))
            import ff8sim
            _P["sim"] = ff8sim, ff8sim.table()
        finally:
            sys.path[:] = path
            sys.modules["fftable"] = ours
    return _P["sim"]


def picture():
    """-> (the plate, with the first four at rest on it; {fin: its poses, whole pictures}; the palette, 768 bytes of 6 bits)"""
    if "art" not in _P:
        import numpy as np
        d = json.loads((SURF / "out/eightways.json").read_text())
        b = base64.b64decode
        idx = np.frombuffer(zlib.decompress(b(d["idx"])), np.uint8).reshape(LINES, 320).copy()
        assert not ((idx >= 64) & (idx < 80)).any(), "the ball's colours are used by the plate"

        def on(ground, name):
            s, out = d["sprites"]["tfin-" + name], ground.copy()
            px = np.frombuffer(b(s["px"]), np.uint8).reshape(s["h"], s["w"])
            win = out[s["y"]:s["y"] + s["h"], s["x"]:s["x"] + s["w"]]
            win[px != 0] = px[px != 0]
            return out
        plate, poses, there = idx, {}, [n for n, _ in FINS[:NFL - TURNS]]
        for n in there:
            plate = on(plate, n + "-0")
        for n, ks in FINS:                          # (one that is always there: its poses on the plate WITHOUT it, or it would show at rest under the others)
            ground = plate.copy()
            if n in there:
                s = d["sprites"]["tfin-%s-0" % n]
                win = np.s_[s["y"]:s["y"] + s["h"], s["x"]:s["x"] + s["w"]]
                ground[win] = idx[win]
            poses[n] = [on(ground, "%s-%s" % (n, k)) for k in ks]
            if n not in there:
                poses[n].append(plate)              # FIN_AWAY: it is not there
        pal = bytearray(v >> 2 for v in b(d["pal"]))
        pal += bytes(768 - len(pal))
        _P["art"] = plate, poses, bytes(pal)
    return _P["art"]


def art(card):
    if card != "vga":
        return E.art(card)
    plate, _, pal = picture()
    return [bytes(r) for r in plate], pal


def sprites(card):
    if card != "vga":
        return E.sprites(card)
    if "fins" not in _P:
        plate, poses, _ = picture()
        _P["fins"] = [dict(N.fin(n, poses[n], plate, MOST), drv=("FLIP", i), cls="MUST") for i, (n, _) in enumerate(FINS)]
        room = 65536 // 80 * 80 - F.FLIP_STORE * 80
        strips = [((LINES + r) * 80 + 16, 64) for r in range(F.SIDE_H)]        # (nothing else is there: this table has no loose thing)
        _P["side"] = N.beside(_P["fins"][:-TURNS], N.laid(_P["fins"], TURNS)[1] - room, strips, F.FLIP_STORE * 80)
        _P["at"], _P["store"] = N.laid(_P["fins"], TURNS)
        assert _P["store"] <= room
    return _P["fins"]


def flip_store(card):
    if card != "vga":
        return E.flip_store(card)
    f = sprites("vga")
    b = b"".join(r for q in f[:-TURNS] for r in N.kept(q)) + N.flat([r for q in f[-TURNS // 2:] for r in N.kept(q)])
    b += bytes(-len(b) % 320)
    return [b[i:i + 320] for i in range(0, len(b), 320)]


def vga_side_rows():
    sprites("vga")
    b = bytearray(320 * F.SIDE_H)
    for at, rows in _P["side"].items():
        v, at = b"".join(rows), (at - LINES * 80) * 4
        b[at:at + len(v)] = v
    return [bytes(b[i:i + 320]) for i in range(0, len(b), 320)]


def turn():
    """(the second ball's segment: a head that says it has no shapes, then both pairs' runs; FFO_TURN)"""
    f, head = sprites("vga"), bytearray(A["FFBV_BODY"])
    top, n0 = N.runs(f[4:6])
    low, n1 = N.runs(f[6:8])
    last, first = max(q["y"] + q["h"] for q in f[4:6]), min(q["y"] for q in f[6:8])
    assert first - last > 200 + 32, "a view has both pairs, or nearly"
    return bytes(head) + top + low, struct.pack("<6H", len(head), n0, len(head) + len(top), n1, F.FLIP_STORE * 80 + _P["at"][4], (last + first - 200) // 2)


def flip_chunk(card, store):
    if card != "vga":
        return E.flip_chunk(card, store)
    fl = sprites("vga")
    b = bytearray(A["FFJ_FLIP"] + NFL * A["FFJF_SIZE"])
    for i, f in enumerate(fl):
        struct.pack_into("<HHHHHH", b, A["FFJ_FLIP"] + i * A["FFJF_SIZE"], f["x"], f["y"], f["w"], f["h"], 0, len(b))
        b += N.record(f, _P["at"][i])
    struct.pack_into("<HHHHH", b, 0, NPOSE, store, NFL, 0, 1)
    struct.pack_into("<H", b, A["FFJ_FLS"], len(b))
    bk = bytearray(A["FFBK_SIZE"])
    struct.pack_into("<BBH", bk, 0, NFL, MOST | TURNS << 4, 1 + 3)            # (the plate is those four's pose 3: FIN_AWAY)
    b += bk
    struct.pack_into("<H", b, A["FFJ_DRV"], len(b))
    b += b"".join(bytes([A["FFJK_FLIP"], i, 0, 0, A["FFJC_MUST"], 0]) for i in range(NFL))
    struct.pack_into("<H", b, A["FFJ_PAIR"], len(b))
    return bytes(b + bytes(2))


_BALL_CHUNK = F.ball_chunk


def ball_chunk(card):
    if card != "vga":
        return E.ball_chunk(card)
    b = bytearray(_BALL_CHUNK(card))
    b += bytes(len(b) & 1)
    lists, n = N.change_table(sprites("vga"), _P["at"])
    struct.pack_into("<HHH", b, A["FFBV_PAIR"], len(b), NFL * NPOSE ** 2, n)
    return bytes(b + lists)


def konst(card):
    m, t = model()
    return m.build_constants(F.RATES[card], t)


def konst_chunk(card):
    """The model's constants by name; 0 for what the engine's own stroke and strike read and this table does not call."""
    _, t = model()
    k = konst(card)
    s = [f["swing"] * (NPOSE - 1) // (len(p) - 1) for f, (_, p) in zip(t["flippers"], FINS)]      # (what a pose is worked out by: FFQ_SWING4)
    k.update({"SWING%d" % i: v for i, v in enumerate(s[:4])}, W_UP=s[4], ACC_UP=s[5], W_DN=s[6], ACC_DN=s[7], DRAG_SH=15,
             STROKE=[v for a, b, c, d in k["STROKE"] for v in (a | b << 8, c | d << 8)])
    out = b""
    for n in A["FFQ_ORDER"]:
        v = k.get(n, 0)
        for x in v if isinstance(v, list) else [v]:
            assert -32768 <= x <= 0xFFFF, n
            out += struct.pack("<H", x & 0xFFFF)
    return out


def props_chunk():
    m, t = model()
    S = m.Sim(t, m.build_constants(140, t))
    d, w = (lambda v: struct.pack("<i", v)), (lambda v: struct.pack("<h", v))
    fin = b""
    for f in S.FL:
        lo, hi = next(b for b, q in zip(S.BAND, S.BANDS) if S.FL.index(f) in q)
        assert max(hi - f["py"], f["py"] - lo, -f["bx0"], f["bx1"]) < 32000    # (fffin.inc: a word's worth from the pivot, anywhere in its band)
        fin += d(f["px"]) + d(f["py"]) + b"".join(map(w, (
            f["len"], f["rest"], f["dir"], f["rb"], f["rt"], f["taper"], 1 if f["key"] == 1 else 2, f["swing"], f["home"], 0 if f["both"] else f["dir"],
            f["bx0"], f["bx1"], f["by0"], f["by1"], max(0, f["px"] + f["bx0"]) >> 8, (f["px"] + f["bx1"]) >> 8)))
    band = b"".join(d(a) + d(b) + bytes([2 * i, 2 * j]) for (a, b), (i, j) in zip(S.BAND, S.BANDS))
    vals = dict(FIN=fin, FINB=band, TURN=turn()[1], WET=d(t["wet0"]))
    out = bytearray()
    for n, size in A["FFO_ORDER"]:
        v = bytes([t["regions"].get(n[2:], 255)]) if n.startswith("R_") else vals.get(n, bytes(size))
        assert len(v) == size, n
        out += v
    assert len(out) == A["FFO_SIZE"]
    for x, y, vx, vy, on in t["places"]:
        out += d(x) + d(y) + w(vx) + w(vy) + w(on)
    return bytes(out)


def model_check():
    m, t = model()
    f = m.ffsim
    bad = [n for n, v in (("FFEV_FLIP", f.EV_FLIP), ("FFEV_BUMPER", f.EV_BUMPER), ("FFEV_STANDUP", f.EV_STANDUP), ("FFI_PLUNGE", f.K_PLUNGE),
                          ("FFST_PLAY", m.ST_PLAY), ("F8_PLACES", m.PLACES), ("F8_N", len(t["flippers"]))) if A[n] != v]
    assert (A["FFIN_SIZE"], A["FFIB_SIZE"], A["FFTN_SIZE"], A["F8P_SIZE"]) == (40, 10, 12, 14)
    if bad:
        raise SystemExit("ff8table: the model and the source disagree on: " + ", ".join(bad))


def coll_chunks():
    D = model()[1]["data"]
    return bytes(D["map0"]), bytes(D["regions"])


def describe():
    E.describe()
    F.use(A=A, DISPLAYS=[(104, 12), (96, 432)], TABLE=dict(name=b"EIGHT FLIPPERS", code="ff8fins"), NPOSE=NPOSE, simmods=lambda: (model()[0].ffsim, model()[1]),
          sim=lambda card: model()[0].Sim(model()[1], konst(card)), model_check=model_check, konst_chunk=konst_chunk, props_chunk=props_chunk,
          coll_chunks=coll_chunks, art=art, sprites=sprites, flip_store=flip_store, vga_side_rows=vga_side_rows, flip_chunk=flip_chunk, ball_chunk=ball_chunk,
          second_ball=lambda: turn()[0], cover_bits=lambda card: None if card == "vga" else E.cover_bits(card),
          attract_chunk=lambda: None, help_words=lambda: None)
    return F


if __name__ == "__main__":
    describe()
    for f in sprites("vga"):
        print("ff8table: %-6s box %2d x %2d at (%d, %d): clean %d and %s = %d addresses" % (
            f["name"], f["w"], f["h"], f["x"], f["y"], sum((q[1] - q[0]) * (q[3] - q[2]) for q in f["clean"]),
            " ".join(str(sum((q[1] - q[0]) * (q[3] - q[2]) for q in p)) for p in f["bands"]), N.size(f)))
    print("ff8table: %d addresses beside the compose buffer; the store %d of 8,560, each pair of the turns' %d and %d; RAM for both %d bytes" % (
        sum(len(r) for v in _P["side"].values() for r in v) // 4, _P["store"], sum(map(N.size, sprites("vga")[4:6])), sum(map(N.size, sprites("vga")[6:8])), len(turn()[0])))
    F.main()
