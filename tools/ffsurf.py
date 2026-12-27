#!/usr/bin/env python3
"""Build EIGHT WAYS' table file, EIGHTWAY.FFT (docs/FLIPPER-SPEC.md 120).

    python3 tools/ffsurf.py -o build/EIGHTWAY.FFT [--report]

EIGHT WAYS' DESCRIPTION for tools/fftable.py, which builds the file, on tools/ffesc.py's
terms: every name here that fftable.py has too stands in its place (fftable.use).

Where each thing comes from (under docs/plans/floppy-flipper/):
  the VGA's plate   surf/out/eightways.json: its index picture, its palette, its runs, the
                    looks, the waves' pictures and the eight flippers' poses
  the small cards'  surf/cards/out/: the two plates, the flippers' strips, a CGA's moods
  the model         surf/model/: osim.py build_constants(rate, table), eightways.table.*
  the ball          surf/ball/out/ (BALL below; surf/ball/SBALL.md)
  the show          tools/ffsurfshow.py: what it says and plays, attract, the help pages
WHAT STANDS IN for a later wave's: the cast is as a game begins with it, on the plate (docs/plans/FLOPPY-FLIPPER-SURF-ENGINE.md 3a).
"""
import base64
import json
import re
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import fftable as F                                # noqa: E402
import ffesc as E                                  # noqa: E402  (what a block of colours is made with)
import fffins as N                                 # noqa: E402  (a table's own flippers on the VGA)
import ffk640 as K                                 # noqa: E402  (a small card's box)
import ffsurfshow as SHOW                          # noqa: E402  (what it says and plays)
import ffsurfcast as SC                            # noqa: E402  (who stands about in it, and what goes about: the VGA's)

SURF = F.PLAN / "surf"
A = F.abi("ffoca.inc")
SRC = (ROOT / "apps/flipper/ffocp.inc").read_text()
LINES, HROWS, NFL, TURNS, MOST, NPOSE, AWAY = 640, 1000, 8, 4, 6, 5, 3
DISPLAYS = [(104, 12), (96, 432)]
BALL = "ew-ball-beach.json"
RATES = F.RATES
FINS = [("left", ("a2", "a1", "0", "1", "2")), ("right", ("a2", "a1", "0", "1", "2")), ("left2", ("0", "1", "2")), ("right2", ("0", "1", "2")),
        ("left3", ("0", "1", "2")), ("right3", ("0", "1", "2")), ("left4", ("0", "a1", "a2")), ("right4", ("0", "a1", "a2"))]
OWN = 2                                            # his own two are always there, and at rest on the plate
# WHAT STANDS IN ONE PLACE is painted on the VGA's plate as a game begins with it (play.src.html draw(), its order), as the small cards'
# plates have it: whatever writes its other pictures keeps what differs from these (surf/fit.py exact())
CAST = ("face-calm", "pouch0", "pelfin", "boy-idle", "clam-open", "moray-out", "wreckfin")
CARDPOSE = {5: ("down2", "down1", "rest", "up1", "up2"), "up": ("rest", "up1", "up2", "bare"), "down": ("rest", "down1", "down2", "bare")}
_P, b64 = {}, base64.b64decode


def here(name):
    """A number of apps/flipper/ffocp.inc's own."""
    m = re.search(r"^%s\s+equ\s+(\w+)" % name, SRC, re.M)
    return int(m.group(1).rstrip("h"), 16 if m.group(1)[-1] == "h" else 10)


# --------------------------------------------------------------------------
# the model
# --------------------------------------------------------------------------
def model():
    """(osim, the compiled table, otable). otable.py imports sim/'s module `fftable`, whose name is ours: sim/'s stands in while the three
    are loaded (as ffesc.esim_)."""
    if "sim" not in _P:
        ours, path = sys.modules.pop("fftable"), list(sys.path)
        try:
            sys.path[:0] = [str(SURF / "model"), str(F.PLAN / "sim")]
            import osim
            import otable
            _P["sim"] = osim, otable.load(), otable
        finally:
            sys.path[:] = path
            sys.modules["fftable"] = ours
    return _P["sim"]


def konst(card):
    m, t, _ = model()
    return m.build_constants(RATES[card], t)


def sim(card):
    """A fresh OSim at the card's step rate (tests/flipper/ffo2.py)."""
    m, t, _ = model()
    return m.OSim(t, konst(card))


def model_check():
    """What ffoca.inc repeats of the model BY NAME: events, states, holds, paths, region ids and the rest. Refused when one has moved there."""
    m, t, _ = model()
    bad = []
    ours = dict(JACKPOT="JACKPOT_", DROP="DROP_", GAMEOVER="OVER")
    for n, v in m.EV.items():
        if A.get("FFEV_" + ours.get(n, n)) != v:
            bad.append("EV_" + n)
    if A["FFEV_LAST"] != max(m.EV.values()):
        bad.append("the last event")
    for ours, theirs, names in (("FFST_", "ST_", "PLAY WAIT CARRY OVER HOLD"), ("FFOH_", "H_", "NONE GONDOLA HANG SUNSET SPOUT GOLD PEARL SCOOP HOOK FLAT GAMEOVER SHUT"),
                                ("FFOP_", "P_", "URCHIN CRAB TOSSL TOSSR SPOUTL SPOUTR HOLE FLAT RIDE"), ("FFOF_", "", "PELICAN BOY DIVER BOAT CLAM MORAY"),
                                ("FFOL_", "", "URCHIN CRAB FLAT"), ("FFOW_", "W_", "BIG RIGHT HIT"), ("FFOT_", "TH_", "NONE GOES FLIES HOME")):
        bad += [theirs + n for n in names.split() if A[ours + n] != getattr(m, theirs + n)]
    src = (ROOT / "apps/flipper/ffoca.inc").read_text()
    for n in "GONDOLA GULL THIEF PELICAN BOY BOOM EYE BOAT MORAY DIVER".split():
        if 1 << int(re.search(r"^FFOB_%s_\s+equ 1 << (\d+)" % n, src, re.M).group(1)) != getattr(m, "B_" + n):
            bad.append("B_" + n)
    for n in "BOAT BOOML BOOMR PELICAN BOY EYE CLAM GONDOLA MORAY".split():
        if A["FFOR_" + n] != t["regions"][n]:
            bad.append("the region " + n)
    if (t["regions"]["BUMPER1"], t["regions"]["STANDUP1"], t["regions"]["BODY"]) != (A["FFOR_BOAT"], A["FFOR_PELICAN"], A["FFOR_GONDOLA"]):
        bad.append("BUMPER1, STANDUP1 or BODY")
    if m.NEED != [2, 2, 2, 1, 1, 1] or m.MANY != A["FFOC_MANY"] or m.SCORE_MAX != A["FFOC_SCOREMAX"]:
        bad.append("NEED, MANY or SCORE_MAX")
    if (t["cols"], t["rows"], t["reg_cols"], t["reg_rows"], t["cell"]) != (160, LINES // 2, 80, LINES // 4, [2, 2]) or t["patches"]:
        bad.append("the grid")
    if [f["name"] for f in t["flippers"]] != [n for n, _ in FINS]:
        bad.append("the flippers' order")
    if (A["FFIN_SIZE"], A["FFIB_SIZE"], A["FFTN_SIZE"], len(t["diver"]["pts"])) != (40, 10, 12, 6):
        bad.append("the flippers' records, or the diver's way")
    if bad:
        raise SystemExit("ffsurf: osim.py and apps/flipper/ffoca.inc disagree on: " + ", ".join(bad))
    cast_check()


def cast_check():
    """apps/flipper/ffocc.inc's names against surf/ocast.py's, one by one and in their order: the boxes, their poses, the loose things' pictures, the timers; and the camera's table."""
    oc, src = SHOW.module("ocast", "ocast.py"), (ROOT / "apps/flipper/ffocc.inc").read_text()
    up = lambda v: [q.upper().replace("-", "_") for q in v]        # noqa: E731
    lines = lambda m: [[w.strip() for w in q.split(",")] for q in re.findall(r"^    %s ([A-Z].*)$" % m, src, re.M)]      # noqa: E731
    things = {k.rstrip("0"): v for k, v in oc.GOES.items() if k not in ("GULL1", "GULL2")}
    bad = [n for n, a, b in (("a box or a pose", lines("FFOXB"), [[k] + up(v) for k, v in oc.POSES.items()]), ("a loose thing's picture", lines("FFOGS"), [[k] + up(things[k]) for k in
           ("GULL", "DIVER", "SHOAL", "BOTTLE", "PUFF")]), ("a timer", lines("FFOTS")[0], up(oc.TIMERS)),
           ("the lift", [int(v) for q in re.findall(r"^    db (-?\d+(?:, -?\d+){12,})$", src, re.M) for v in q.split(",")], oc.LIFT[0] + oc.LIFT[1])) if a != b]
    if bad:
        raise SystemExit("ffsurf: surf/ocast.py and apps/flipper/ffocc.inc disagree on: " + ", ".join(bad))


# what the engine's own stroke, strike and kickers read and this table has none of: 0 (and DRAG_SH a speed no ball has)
NONE_HERE = ("FRIC_N SLING_MIN SLING_V W_UP ACC_UP W_DN ACC_DN W_SOFT ACC_UP2 FBOX CAP0 CAP_U1 CAP_K1 CAP_K2 WCAP_K WCAP_MIN NUDGE NUDGE_COOL "
             "TILT_ADD TILT_MAX FBOX_FIT CAP_SCALE").split()
SIGNED = {"DIVE", "D_AIR", "D_TOP", "D_SEA", "BOB"}


def konst_chunk(card):
    """The model's constants by name, in ffoca.inc's order; the lists as the code reads them."""
    _, t, _ = model()
    k = konst(card)
    assert k["STEPS"] == F.RATES[card] // F.FPS[card] == 4 and k.pop("RATE") == F.RATES[card]
    swing = [f["swing"] * (NPOSE - 1) // (len(p) - 1) for f, (_, p) in zip(t["flippers"], FINS)]     # (what a pose is worked out by: FFQ_SWING4)
    ways = k.pop("WAYS")
    at = [sum(map(len, ways[:i])) for i in range(len(ways) + 1)]
    r = runs_by_name()
    show = [round(65536 * 1000 * f / (ms(n, look) * F.RATES[card])) for n, f in (("skin", 1), ("current", 1.4), ("sea", 1), ("under", 1)) for look in LOOKS[:3]]
    assert {n: len(r[n]["frames"]) for n in ("skin", "current", "sea", "under")} == {n: here("FFON_" + n.upper()) for n in ("skin", "current", "sea", "under")}
    own = dict({"SWING%d" % i: v for i, v in enumerate(swing[:4])}, **{n: 0 for n in NONE_HERE})
    own.update(W_UP=swing[4], ACC_UP=swing[5], W_DN=swing[6], ACC_DN=swing[7], DRAG_SH=15, WAYAT=at, WAYS=[v for w in ways for g in w for v in g], SHOW=show,
               STROKE=[v for a, b, c, d in k.pop("STROKE") for v in (a | b << 8, c | d << 8)], DIVE=[v for p in k.pop("DIVE") for v in p])
    for n in ("D_AIR", "D_TOP", "D_SEA", "BOB"):
        v = k.pop(n)
        assert 1 <= len(v) <= 3 and v == sorted(v)
        own[n] = v + [A["FFOC_NOSH"]] * (3 - len(v))
    clash = set(own) & set(k)
    assert not clash, "the model has a constant of a name this makes: %s" % sorted(clash)
    k.update(own)
    out = bytearray()
    for n in A["FFQ_ORDER"]:
        if n not in k:
            raise SystemExit("ffsurf: ffoca.inc names the constant %s; osim.build_constants() has none" % n)
        v, want = k.pop(n), A["FFQA"].get(n)
        assert (want is None) == isinstance(v, int) and (want is None or len(v) == want), "the constant %s is %r and ffoca.inc has %s words for it" % (n, v, want or 1)
        for x in [v] if want is None else v:
            if not (0 <= x <= 0xFFFF or n in SIGNED and -32768 <= x < 0):
                raise SystemExit("ffsurf: the constant %s = %d does not fit a word" % (n, x))
            out += struct.pack("<H", x & 0xFFFF)
    if k:
        raise SystemExit("ffsurf: the model has constants the engine does not read: %s (ffoca.inc's FFQ list, and the port)" % ", ".join(sorted(k)))
    return bytes(out)


def props_chunk():
    """FFC_PROPS: the fixed record (FFO_*, to FFO_SIZE), and what is read where it is."""
    m, t, _ = model()
    S = m.OSim(t, m.build_constants(140, t))
    d, w = (lambda v: struct.pack("<i", v)), (lambda v: struct.pack("<H", v & 0xFFFF))
    at = lambda p: d(p[0]) + d(p[1])                              # noqa: E731
    fin = b""
    for f in S.FL:
        lo, hi = next(b for b, q in zip(S.BAND, S.BANDS) if S.FL.index(f) in q)
        assert max(hi - f["py"], f["py"] - lo, -f["bx0"], f["bx1"]) < 32000    # (fffin.inc: a word's worth from the pivot, anywhere in its band)
        fin += at((f["px"], f["py"])) + b"".join(map(w, (
            f["len"], f["rest"], f["dir"], f["rb"], f["rt"], f["taper"], 1 if f["key"] == 1 else 2, f["swing"], f["home"], 0 if f["both"] else f["dir"],
            f["bx0"], f["bx1"], f["by0"], f["by1"], max(0, f["px"] + f["bx0"]) >> 8, (f["px"] + f["bx1"]) >> 8)))
    g = t["gulls"]
    vals = dict(FIN=fin, FINB=b"".join(d(a) + d(b) + bytes([2 * i, 2 * j]) for (a, b), (i, j) in zip(S.BAND, S.BANDS)), TURN=turn()[1],
                WET0=d(t["wet0"]), WETH=w(t["wet1"] - t["wet0"]), GONDOLA=at((t["gondola"]["x"], t["gondola"]["y"])), GONDOLA_R=w(t["gondola"]["r"]),
                MORAY=at((t["moray"]["x"], t["moray"]["y"])), MORAY_R=w(t["moray"]["r"]), GULL_R=w(t["gull_r"]), THIEF_R=w(t["thief_r"]), DIVER_R=w(t["diver"]["r"]),
                EDGE=at(t["edge"]), DUNK=at(t["dunk"]), BREATH=d(t["breath"]), GULLX=w(g["x"]), GULLY=w(g["y"]), GULLRX=w(g["rx"]), GULLRY=w(g["ry"]),
                PIER=b"".join(map(w, t["pier"])), OFF=b"".join(map(w, t["off"])), RIDES=at(t["rides"][0]) + at(t["rides"][1]),
                DIVEP=b"".join(w(v) for p in t["diver"]["pts"] for v in p))
    vals.update({n.upper(): at(t[n]) for n in ("wait", "launch", "gondola_in", "gondola_out", "pelican_out", "boy_out", "gold_out", "clam_in", "clam_out")})
    out = bytearray()
    for n, size in A["FFO_ORDER"]:
        v = bytes([t["regions"].get(n[2:], 255)]) if n.startswith("R_") else vals.get(n)
        if v is None:
            assert n in ("FLIP", "GATE", "BANK", "PAD0", "PAD"), "nothing fills FFO_%s" % n
            v = bytes(size)
        assert len(v) == size, "FFO_%s is %d bytes in ffoca.inc and %d here" % (n, size, len(v))
        out += v
    assert len(out) == A["FFO_ALL"] and not len(out) & 1
    return bytes(out)


def coll_chunks():
    """The map; and the regions grid ALONE: there is no level 1."""
    D = model()[1]["data"]
    assert (len(D["map0"]), len(D["regions"])) == (160 * (LINES // 2), 80 * (LINES // 4))
    return bytes(D["map0"]), bytes(D["regions"])


# --------------------------------------------------------------------------
# the pictures
# --------------------------------------------------------------------------
def put_on(pic, s):
    """A sprite of the picture's laid on a whole one, where it is painted."""
    import numpy as np
    x, y = max(0, s["x"]), max(0, s["y"])
    px = np.frombuffer(b64(s["px"]), np.uint8).reshape(s["h"], s["w"])[y - s["y"]:, x - s["x"]:]
    win = pic[y:y + px.shape[0], x:x + px.shape[1]]
    px = px[:win.shape[0], :win.shape[1]]
    win[px != 0] = px[px != 0]


def art_():
    """surf/out/eightways.json, unpacked: the plate, the palette, the runs, the looks, the waves."""
    if "art" not in _P:
        import numpy as np
        d = json.loads((SURF / "out/eightways.json").read_text())
        i = np.frombuffer(zlib.decompress(b64(d["idx"])), np.uint8).reshape(LINES, 320).copy()
        bare = i.copy()
        for n in CAST:
            put_on(i, d["sprites"][n])
        for x, y in DISPLAYS:                      # (the preview's words are painted in the glass: dark dots)
            i[y:y + 48, x:x + 128] = bare[y:y + 48, x:x + 128] = 80
        assert not ((i[200:424] >= 192) | ((i[200:424] >= 48) & (i[200:424] < 64))).any(), "an end's colours are used between the ends"
        assert not ((i >= 64) & (i < 80)).any(), "the ball's colours are used by the plate"
        pal = np.frombuffer(b64(d["pal"]), np.uint8).reshape(-1, 3)
        pal = np.concatenate([pal, np.zeros((256 - len(pal), 3), np.uint8)])
        runs = {r["name"]: dict(r, frames=[b64(f) for f in r["frames"]], **{k: b64(r[k]) for k in ("on", "off") if k in r}) for r in d["runs"]}
        looks = {s["id"]: dict(art=s["art"] and b64(s["art"]), low=s["art_low"] and b64(s["art_low"]), runs={n: ([b64(f) for f in q["frames"]], q["ms"])
                                                                                                       for n, q in s["runs"].items()}) for s in d["scenes"]}
        waves = {}
        for size in ("small", "big"):
            q = next(e for e in d["events"] if e["id"] == "wave-" + size)["runs"]
            assert set(q) == {"sea", "current", "under"} and all(v["ms"] == 100 and len(v["frames"]) == here("FFON_WAVE") for v in q.values())
            waves[size] = {n: [b64(f) for f in v["frames"]] for n, v in q.items()}
        ev = lambda e, n: [b64(f) for f in next(q for q in d["events"] if q["id"] == e)["runs"][n]["frames"]]      # noqa: E731
        N = here("FFON_FEEL")
        feels = [f for e in MOODS for f in ev(e, "skin")[:14:14 // N]]       # (a tenth each: the stripes go by at the page's pace, every second picture)
        splash = {n: [ev("splash", n)[k] for k in ks] for n, ks in (("current", (0, 2, 5)), ("under", (0, 1, 2)))}
        assert here("FFON_SPLASH") == 3 and len(feels) == 3 * N
        _P["art"] = dict(idx=i, bare=bare, pal=pal, runs=runs, looks=looks, waves=waves, feels=feels, splash=splash, low=b64(d["low_art"])[:48], sprites=d["sprites"])
    return _P["art"]


def picture():
    """-> (the plate, his own two at rest on it; {fin: its poses, whole pictures, the plate for one that is not there})"""
    if "fins" not in _P:
        import numpy as np
        a = art_()

        def on(ground, name):
            out = ground.copy()
            put_on(out, a["sprites"]["tfin-" + name])
            return out
        plate, poses = a["idx"], {}
        for n, _ in FINS[:OWN]:
            plate = on(plate, n + "-0")
        for i, (n, ks) in enumerate(FINS):         # (one that is always there: its poses on the plate WITHOUT it, or it would show at rest under the others)
            ground = plate.copy()
            if i < OWN:
                s = a["sprites"]["tfin-%s-0" % n]
                win = np.s_[s["y"]:s["y"] + s["h"], s["x"]:s["x"] + s["w"]]
                ground[win] = a["idx"][win]
            poses[n] = [on(ground, "%s-%s" % (n, k)) for k in ks] + ([plate] if i >= OWN else [])
            if n in WORN:
                poses[n] = worn(n, poses[n], plate)
        assert all((poses[n][2] == plate).all() for n, _ in FINS[:OWN])
        _P["fins"] = plate, poses
    return _P["fins"]


WORN = dict(left2=("pouch0", "pelfin"), right2=("boy-idle",))                  # whose place on the glass a fin's bands have a part of, and who stands there without it
GONE = dict(left2=("pouch0",), right2=("boy-one",))


def worn(n, pics, plate):
    """A FIN THAT IS WON LEAVES THE FEET OF WHO WORE IT, and that place is in part the fin's own bands' (an address is one thing's): so in the poses of the fin that is there, those addresses
    have the feet without it. Which they are is what its bands cover, and its bands are worked out from its poses: round, until they are the same."""
    import numpy as np
    bare = art_()["bare"].copy()
    for s in GONE[n]:
        put_on(bare, art_()["sprites"][s])
    had = np.zeros((LINES, 320), bool)
    for s in WORN[n] + GONE[n]:
        q = np.zeros((LINES, 320), np.uint8)
        put_on(q, art_()["sprites"][s])
        had |= q != 0
    mask, out = np.zeros((LINES, 80), bool), pics
    for _ in range(9):
        f = N.fin(n, out, plate, MOST)
        now = mask.copy()
        for q in [f["clean"]] + f["bands"]:
            for y0, y1, x0, x1 in q:
                now[f["y"] + y0:f["y"] + y1, f["x"] + x0:f["x"] + x1] = True
        if (now == mask).all():
            return out
        mask = now
        m = np.repeat(mask, 4, 1) & had
        out = []
        for p in pics[:-1]:
            a, own = p.copy(), p != plate
            a[m & ~own] = bare[m & ~own]
            out.append(a)
        out.append(plate)
    raise SystemExit("ffsurf: %s's bands and the feet beside them come to no end" % n)


def card_picture(name):
    import numpy as np
    from PIL import Image
    im = Image.open(SURF / "cards/out" / name)
    assert im.mode == "P", name
    return np.array(im)


def cards():
    if "cards" not in _P:
        d = json.loads((SURF / "cards/out/ew-props.json").read_text())
        _P["cards"] = d, {p["id"]: p for p in d["props"]}
    return _P["cards"]


def card_fins(card):
    """(a small card's plate, [flipper][pose] whole pictures of it: the four or five poses there are)"""
    if card not in _P:
        plate = card_picture("ew-%s-plate.png" % card)
        assert plate.shape == ((HROWS, 640) if card == "herc" else (LINES, 320))
        out = []
        for i, (n, ks) in enumerate(FINS):
            r = cards()[1]["fin_" + n]
            strip = card_picture("props/fin_%s-%s.png" % (n, card))
            s = 2 if card == "herc" else 1
            x0, y0 = r["box"][0] * s, int(r["box"][1] * (1.56 if card == "herc" else 1) + 1e-6)
            pics = []
            for p in CARDPOSE[5 if len(ks) == 5 else "down" if n[-1] == "4" else "up"]:
                x, y, w, h = r["strip"][card][p]
                pics.append(plate.copy())
                pics[-1][y0:y0 + h, x0:x0 + w] = strip[y:y + h, x:x + w]
                assert (pics[-1] == plate).all() == (p == ("rest" if i < OWN else "bare")), "%s's %s is, or is not, the %s plate" % (n, p, card)
            out.append(pics)
        _P[card] = plate, out
    return _P[card]


def art(card):
    if card != "vga":
        return [bytes(r) for r in card_fins(card)[0]], None
    return [bytes(r) for r in picture()[0]], first_palette()


def sprites(card):
    """The eight flippers, and nothing else yet: in bands on the VGA (fffins.py), whole boxes on the others."""
    key = "sprites", card
    if key in _P:
        return _P[key]
    if card != "vga":
        plate, fins = card_fins(card)
        _P[key] = [dict(K.boxed(card, p, plate), drv=("FLIP", i), cls="MUST", name=FINS[i][0]) for i, p in enumerate(fins)]
        return _P[key]
    plate, poses = picture()
    f = _P[key] = [dict(N.fin(n, poses[n], plate, MOST), drv=("FLIP", i), cls="MUST") for i, (n, _) in enumerate(FINS)]
    room = 65536 // 80 * 80 - F.FLIP_STORE * 80
    strips = [((LINES + r) * 80 + c, n) for c, r, n in SC.strips()]            # (what the loose things' cells leave)
    _P["side"] = N.beside(f[:-TURNS], N.laid(f, TURNS)[1] - room, strips, F.FLIP_STORE * 80)
    _P["at"], _P["store"] = N.laid(f, TURNS)
    assert _P["store"] <= room
    return f


def card_store(card):
    """A small card's poses, those there are of each: (their bytes, {flipper: where its first is}, the boxes for the file). A flipper of
    four has no fifth (nobody asks for it: FFQ_SWING4), so the spans the module makes for one read the next one's bytes; behind the last there are as many."""
    out, at, boxes = bytearray(), [], []
    for f in sprites(card):
        at.append(len(out))
        out += b"".join(F.pack_rows(p, 2 if card == "cga" else 1) for p in f["data"])
        boxes.append((f["w"], f["h"], len(f["data"])))
    f = sprites(card)[-1]
    return bytes(out) + bytes(f["w"] * f["h"]), at, boxes + [(0, f["w"] * f["h"], 1)]


def flip_store(card):
    if card == "cga":
        return card_store(card)[0]
    if card == "herc":
        return bytes(16)                           # (its poses are behind the regions grid, all eight: flip_store6)
    f = sprites("vga")
    b = b"".join(r for q in f[:-TURNS] for r in N.kept(q)) + N.flat([r for q in f[-TURNS // 2:] for r in N.kept(q)])
    b += bytes(-len(b) % 320)
    return [b[i:i + 320] for i in range(0, len(b), 320)]


def flip_store6():
    return card_store("herc")[0]


def pose_boxes(card):
    return card_store(card)[2] if card == "cga" else [(0, 16, 1)]


def pose_boxes6():
    return card_store("herc")[2]


def vga_side_rows():
    sprites("vga")
    b = bytearray(320 * F.SIDE_H)
    for at, rows in _P["side"].items():
        v, at = b"".join(rows), (at - LINES * 80) * 4
        b[at:at + len(v)] = v
    return [bytes(b[i:i + 320]) for i in range(0, len(b), 320)]


def turn():
    """(both turning pairs' runs, FFO_TURN): they lie behind the regions grid, in its claim (FLIPPER-SPEC 119.5)"""
    f, base = sprites("vga"), 80 * (LINES // 4)                                # (behind the regions grid)
    top, n0 = N.runs(f[4:6])
    low, n1 = N.runs(f[6:8])
    last, first = max(q["y"] + q["h"] for q in f[4:6]), min(q["y"] for q in f[6:8])
    assert first - last > 200 + 32, "a view has both pairs, or nearly"
    return top + low, struct.pack("<6H", base, n0, base + len(top), n1, F.FLIP_STORE * 80 + _P["at"][4], (last + first - 200) // 2)


def second_ball():
    """What lies in the VGA's second ball's segment: the colours, then the cast's second block."""
    b = pal_block() + cast()[1]
    assert len(b) <= 0xFB00, "the colours and the cast's second block are %d bytes" % len(b)
    return b


def cast():
    """The cast's two blocks (tools/ffcast.py), the second to lie behind the colours; checked, every pose after every other."""
    if "cast" not in _P:
        import numpy as np
        used = np.zeros((LINES, 80), bool)
        for f in sprites("vga"):
            for q in [f["clean"]] + f["bands"]:
                for y0, y1, x0, x1 in q:
                    used[f["y"] + y0:f["y"] + y1, f["x"] + x0:f["x"] + x1] = True
        for x, y in DISPLAYS:
            used[y:y + 48, x // 4:x // 4 + 32] = True
        a = art_()
        bare = np.where(a["idx"] != a["bare"], a["bare"], picture()[0])        # (his own two at rest are on it as they are on the plate)
        _P["boxes"], _P["castcut"] = SC.boxes(picture()[0], bare, a["sprites"], a["pal"], used)
        at, _P["castsaid"] = len(pal_block()), []
        _P["cast"] = SC.C.build(_P["boxes"], 0xFB00, (at, 0xFB00 - at), _P["castsaid"].append)
        SC.C.checked(_P["boxes"], _P["cast"], used, at)
    return _P["cast"]


def place_check():
    """What apps/flipper/ffocv.inc repeats of where the flippers' boxes are and how large the loose things: refused when one has moved out of it."""
    src = (ROOT / "apps/flipper/ffocv.inc").read_text()

    def table(name):
        out = []
        for ln in src[src.index("\n" + name + ":") + 1:].split("\n")[1:]:
            if not re.match(r"\s+d[bw] ", ln):
                return out
            out += [int(v) for v in ln.split(";")[0].split(None, 1)[1].split(",")]
    q, h = table("ffov_place"), table("ffov_halves")
    for k, f in enumerate(sprites("vga")):
        x, y, a, b = q[4 * k:4 * k + 4]
        if x - a > 4 * f["x"] or x + a < 4 * (f["x"] + f["w"]) or y - b > f["y"] or y + b < f["y"] + f["h"]:
            raise SystemExit("ffsurf: ffocv.inc's ffov_place has not the whole of flipper %s's box" % f["name"])
    a = art_()
    pics = SC.pictures(a["sprites"], a["pal"])
    slots = [(0, 16)] * 3 + [(SC.FIRST["DIVER"], SC.FIRST["SHOAL"]), (SC.FIRST["SHOAL"], SC.FIRST["BOTTLE"]), (SC.FIRST["BOTTLE"], SC.FIRST["PUFF"]), (SC.FIRST["PUFF"], SC.FIRST["PEEK"])]
    for i, (lo, hi) in enumerate(slots):
        for k in range(lo, hi):
            (ph, pw), (_, hx, hy) = SC.drawn(k, a["sprites"], a["pal"]).shape, pics[k]
            if max(hx, pw - hx) + 2 > h[2 * i] or max(hy, ph - hy) > h[2 * i + 1]:
                raise SystemExit("ffsurf: picture %d is larger than ffocv.inc's ffov_halves has it for slot %d" % (k, i))


def flip_chunk(card, store):
    """FFC_FLIP (FLIPPER-SPEC 13, 80, 119.4); on the VGA two sprites a loose thing behind the flippers', which have no poses (81)."""
    fl = sprites(card)
    nspr = NFL + (2 * len(SC.SLOTS) if card == "vga" else 0)
    b = bytearray(A["FFJ_FLIP"] + nspr * A["FFJF_SIZE"])
    for i, f in enumerate(fl):
        at = 0 if card == "vga" else card_store(card)[1][i] + (80 * (LINES // 4) if card == "herc" else 0)
        struct.pack_into("<HHHHHH", b, A["FFJ_FLIP"] + i * A["FFJF_SIZE"], f["x"], f["y"], f["w"], f["h"], at, len(b))
        b += N.record(f, _P["at"][i]) if card == "vga" else bytes(v for q in (f["rows"] + [f["rows"][-1]] * NPOSE)[:NPOSE] for v in q)
    b += bytes(len(b) & 1)
    for i in range(NFL, nspr):                     # (their lines, for a pose nobody asks for: the first one's)
        struct.pack_into("<HHHHHH", b, A["FFJ_FLIP"] + i * A["FFJF_SIZE"], 0, 0, 1, 1, 0, A["FFJ_FLIP"] + nspr * A["FFJF_SIZE"])
    struct.pack_into("<HHHHH", b, 0, NPOSE, store, nspr, 0, 1)
    struct.pack_into("<H", b, A["FFJ_FLS"], len(b))
    bk = bytearray(A["FFBK_SIZE"])
    if card == "vga":
        struct.pack_into("<BBH", bk, 0, NFL, MOST | TURNS << 4, 1 + AWAY)      # (the plate is the turning four's pose AWAY)
        struct.pack_into("<H", bk, A["FFBK_PAL"], 0xFFFF)                       # (ffvsplit.inc: the block is in FFL_BALL1's segment)
    else:
        struct.pack_into("<HH", bk, 0, NFL, 0)
        struct.pack_into("<H", bk, A["FFBK_SEG"], card == "herc")
    if card == "cga":                              # (its moods: 3D8h and 3D9h each, ffocp.inc ffo_mood's order)
        struct.pack_into("<H", bk, A["FFBK_PAL"], len(b) + len(bk))
        bk += b"".join(bytes([c["mode_3D8"], c["colour_3D9"]]) for c in cards()[0]["cga_sets"])
    if card == "vga":
        place_check()
        ball_chunk(card)
        los = len(b) + len(bk)
        struct.pack_into("<H", bk, A["FFBK_LOOSE"], los)
        bk += SC.loose_records(NFL, LINES, _P["loose"])(los)
        bk += bytes(len(b) + len(bk) & 1)
        struct.pack_into("<H", bk, A["FFBK_PLAY"], len(b) + len(bk))            # (the module keeps none of what is behind)
    b += bk
    struct.pack_into("<H", b, A["FFJ_DRV"], len(b))
    b += b"".join(bytes([A["FFJK_FLIP"], i, 0, 0, A["FFJC_MUST"], 0]) for i in range(NFL)) + bytes([A["FFJK_EVENT"], 0, 0, 0, A["FFJC_MUST"], 0]) * (nspr - NFL)
    struct.pack_into("<H", b, A["FFJ_PAIR"], len(b))
    return bytes(b + bytes(2))


# --------------------------------------------------------------------------
# the colours (FLIPPER-SPEC 111, 120.7; apps/flipper/ffvsplit.inc has the block's layout)
# --------------------------------------------------------------------------
END = {None: 0, "low": 1, "top": 2}
ARTS = E.ARTS
LAMPRUNS = ["finlamps", "air", "bulbs", "gulllamp"]                             # ffocp.inc FFOM_*
CYCLERUNS = ["kelp", "anemone", "glow", "beam", "wind", "rays", "prop", "pennant"]      # by the module's clock: FFO_WAKE has a bit for each
STATERUNS = ["skin", "skin2", "current", "sea", "under", "eye"]                 # ffocp.inc FFOS_*
LOOKS = ["noon", "gold", "deep", "noon", "noon"]                                # ffocp.inc FFOK_*, and two that nobody asks for
MOODS = ["blush", "white", "hunt"]                                             # ffocc.inc FFOFE_*, from 1
SPARE = [(254, 2, 1), (255, 1, 2)]                                              # entries of an end no run has: black, so that a bank says all of its own
six = E.six


def runs_by_name():
    """The picture's runs; his skin, 35 colours, as two: a group is 24 at most."""
    if "runs" not in _P:
        r = dict(art_()["runs"])
        r["skin2"] = dict(r["skin"], start=r["skin"]["start"] + 24, n=11)
        r["skin"] = dict(r["skin"], n=24)
        _P["runs"] = r
    return _P["runs"]


def ms(name, look):
    s = art_()["looks"][look]["runs"].get(name.rstrip("2"))
    return s[1] if s else runs_by_name()[name]["ms"]


def frames(name, look):
    """A run's pictures in a look (a half of his skin's cut out of the whole)."""
    base = name.rstrip("2")
    s = art_()["looks"][look]["runs"].get(base)
    fr = s[0] if s else art_()["runs"][base]["frames"]
    a, r = art_()["runs"][base]["start"], runs_by_name()[name]
    return [f[3 * (r["start"] - a):][:3 * r["n"]] for f in fr]


def behind(name):
    """What stands behind the last look's round in a group's pictures: the small wave's, the big one's, the splash; his moods."""
    a, r = art_(), runs_by_name()
    if name in ("skin", "skin2"):
        o = r[name]["start"] - r["skin"]["start"]
        return [f[3 * o:][:3 * r[name]["n"]] for f in a["feels"]]
    return a["waves"]["small"].get(name, []) + a["waves"]["big"].get(name, []) + a["splash"].get(name, [])


def look_art(look):
    """The 80 colours of a look's art: its 64, then its sixteen of the low end."""
    s = art_()["looks"][look]
    return (s["art"][:192] if s["art"] else art_()["pal"][:64].tobytes()) + (s["low"][:48] if s["low"] else art_()["low"])


def pal_block():
    """ffvsplit.inc's block (ffabi.inc FFZB_*): FFL_BALL1's segment, from its first byte."""
    if "colours" in _P:
        return _P["colours"]
    r = runs_by_name()
    assert set(LAMPRUNS + CYCLERUNS + STATERUNS) == set(r)
    assert [here("FFOS_" + n.upper()) for n in STATERUNS] == list(range(len(STATERUNS))) and here("FFO_WAKE") == (1 << len(CYCLERUNS)) - 1
    assert [here("FFOM_" + n) for n in ("FINS", "AIR", "BULBS", "GULLS")] == [0, 1, 2, 3] and [here("FFOK_" + n.upper()) for n in LOOKS[:3]] == [0, 1, 2]
    fill = lambda names, n: [r[q] for q in names] + [None] * (n - len(names))          # noqa: E731    (a group nobody has: no colours)
    lamps, cycles, states = fill(LAMPRUNS, A["FFZ_NLG"]), fill(CYCLERUNS, A["FFZ_NCYC"]), fill(STATERUNS, A["FFZ_NST"])
    room = A["FFZB_LOOK0"] + A["FFZ_NLOOK"] * A["FFZ_NG"] * A["FFZL_SIZE"]
    base = room + 3 * (80 + A["FFZ_NLAMP"])
    base += base & 1
    tail, seen = bytearray(), {}

    def put(b):
        b = six(b)
        if b not in seen:
            at = tail.find(b)                      # (frames that lie in others' already)
            seen[b] = base + (at if at >= 0 else len(tail))
            if at < 0:
                tail.extend(b)
        return seen[b]
    end = lambda q: END[q["zone"]]                 # noqa: E731
    groups = [(s, n, END[z], 1) for s, n, z in ARTS] + [(64, 16, 0, 1)]
    groups += [(q["start"], q["n"], end(q), 1) if q else (0, 0, 0, 1) for q in lamps]
    groups += [(q["start"], q["n"], end(q), len(q["frames"])) if q else (0, 0, 0, 1) for q in cycles]
    groups += [(q["start"], q["n"], end(q), 1) if q else (SPARE[i] + (1,) if i < len(SPARE) else (0, 0, 0, 1)) for i, q in
               zip([0] * len(STATERUNS) + list(range(A["FFZ_NST"])), states)]
    assert len(groups) == A["FFZ_NG"] and all(n <= 24 and f < 128 for _, n, _, f in groups)
    for z in ("low", "top"):                       # an end's groups are its bank, every entry once
        own = sorted(e for s, n, q, _ in groups if q == END[z] for e in range(s, s + n))
        assert own == [*range(48, 64), *range(192, 256)], "the end %s does not say what every entry of its bank is" % z
    both = [e for s, n, q, _ in groups if not q for e in range(s, s + n)]
    assert len(both) == len(set(both)) and max(both) < 192
    head = bytearray(base)
    fl, fms = flare()
    ball = bytes(v << 2 for v in ball_palette())
    struct.pack_into("<HHHHHBB", head, 0, room, put(b"".join(q["on"] for q in lamps if q)), put(b"".join(q["off"] for q in lamps if q)),
                     put(ball), put(b"".join(fl)), len(fl), E.ticks(fms))
    for i, g in enumerate(groups):
        struct.pack_into("<BBBB", head, A["FFZB_GRP"] + i * A["FFZU_SIZE"], *g)
    # a group by the state: its round in each look, then what behind() says (ffocp.inc ffo_runs)
    byframe = {}
    for n in STATERUNS:
        fr = [f for look in LOOKS[:3] for f in frames(n, look)] + behind(n)
        assert len(fr) < 256
        byframe[n] = put(b"".join(fr)), 3 * r[n]["n"] * len(frames(n, "noon"))
    black = put(bytes(6))
    for k, look in enumerate(LOOKS):
        art80 = look_art(look)
        at = A["FFZB_LOOK0"] + k * A["FFZ_NG"] * A["FFZL_SIZE"]
        recs = [(put(art80[o:o + 48]), 0) for o in (0, 48, 96, 192, 144)] + [(put(ball), 0)]
        o = room + 240
        for q in lamps:                            # (made in the room, dark to begin with)
            recs.append((o, 0))
            o += 3 * q["n"] if q else 0
        for i, q in enumerate(cycles):
            # (a run nobody has: no colours, one frame, and A TIME. The game never wakes it; the help pages wake every run there is, and one of no ticks
            # is due for ever: H hung the game on a VGA)
            recs.append((put(b"".join(frames(CYCLERUNS[i], look))), E.ticks(ms(CYCLERUNS[i], look))) if q else (black, 255))
        for i, q in enumerate(states):
            recs.append((byframe[STATERUNS[i]][0] + byframe[STATERUNS[i]][1] * LOOKS.index(look), 0) if q else (black, 0))
        for i, (src, t) in enumerate(recs):
            struct.pack_into("<HBB", head, at + i * A["FFZL_SIZE"], src, t, 0)
    dark = six(b"".join(q["off"] for q in lamps if q))
    assert len(dark) <= 3 * A["FFZ_NLAMP"]
    head[room + 240:room + 240 + len(dark)] = dark
    _P["colours"] = bytes(head + tail) + bytes(len(tail) & 1)
    return _P["colours"]


def first_palette():
    """The 256 entries a launch begins with: the first look at the low end, every state's first frame, every lamp dark."""
    art80 = look_art("noon")
    pal = bytearray(six(art_()["pal"].tobytes()))
    pal[:144], pal[144:192] = six(art80[:144]), six(art80[192:240])
    for n, r in runs_by_name().items():
        if r.get("zone") != "top":
            pal[3 * r["start"]:3 * (r["start"] + r["n"])] = six(r["off"] if n in LAMPRUNS else frames(n, "noon")[0])
    pal[3 * 254:] = bytes(6)
    return bytes(pal)


# --------------------------------------------------------------------------
# the ball: a beach ball (surf/ball/SBALL.md)
# --------------------------------------------------------------------------
def ball_():
    if "ball" not in _P:
        d = json.loads((SURF / "ball/out" / BALL).read_text())
        d["blob"] = lambda b: F.os88lz.lz4_decompress(b64(b["z"]), b["n"], tail=False)
        _P["ball"] = d
    return _P["ball"]


def ball_pixels(card):
    """ffk640.ball_pixels, of this ball."""
    keep, K.ball_ = K.ball_, ball_
    try:
        return K.ball_pixels(card)
    finally:
        K.ball_ = keep


def ball_palette():
    return bytes(v >> 2 for c in ball_()["pals"]["vga"] for v in c)


def flare():
    """The ball's colours when it is struck: (their frames, ms)."""
    f = ball_()["glow"]["states"]["vga"]["flare"]
    return [b64(v) for v in f["frames"]], f["ms"]


class _Poles:
    """(what fftable.pole_map asks of the ball: its frames' poles)"""
    @property
    def poles(self):
        import numpy as np
        return np.array(ball_()["poles"])


_BALL_CHUNK = F.ball_chunk


def ball_chunk(card):
    b = bytearray(_BALL_CHUNK(card))
    b += bytes(len(b) & 1)
    if card == "vga":
        lists, n = N.change_table(sprites("vga"), _P["at"])
        struct.pack_into("<HHH", b, A["FFBV_PAIR"], len(b), NFL * NPOSE ** 2, n)
        b += lists
        b += bytes(len(b) & 1)
        more, _P["loose"], _ = SC.loose_block(art_()["sprites"], art_()["pal"], len(b))
        b += more
        assert len(b) <= 0xFB00, "the ball's chunk is %d bytes" % len(b)
    return bytes(b)


# --------------------------------------------------------------------------
# the words the engine asks for (none: its displays are its own), the window's pictures
# --------------------------------------------------------------------------
def text_chunk():
    return bytes(A["FFW_SIZE"])


def shots():
    """The desktop window's pictures (ffk640.shots, of this table): him, and what he lies on."""
    import ffshart
    from PIL import Image
    im = Image.fromarray(art_()["pal"][picture()[0]])
    keep = ffshart._source, ffshart.PIC
    full, hole = (68, 158, 252, 382), (72, 186, 248, 362)
    try:
        ffshart._source = lambda variant: im
        ffshart.PIC = {c: (full if p[0] == ffshart.CUT_FULL else hole, p[1], p[2]) for c, p in keep[1].items()}
        return ffshart.shots()
    finally:
        ffshart._source, ffshart.PIC = keep


def describe():
    """This table into fftable: from here fftable.build() is EIGHT WAYS'."""
    K.NPOSE = NPOSE
    F.use(A=A, TABLE=dict(name=b"EIGHT WAYS", code="ffoc", notilt=True), NEEDKB=dict(vga=295, cga=283, herc=310), LINES=LINES, HROWS=HROWS,
          SIDE_Y=LINES, FLIP_STORE=LINES + F.SIDE_H, NPOSE=NPOSE, DISPLAYS=DISPLAYS, CYCLES=[], with_changes=lambda c: c,
          simmods=lambda: (model()[0].ffsim, model()[1]), sim=sim, model_check=model_check, konst_chunk=konst_chunk, props_chunk=props_chunk, coll_chunks=coll_chunks, art=art,
          sprites=sprites, vga_side_rows=vga_side_rows, flip_store=flip_store, flip_chunk=flip_chunk, cover_bits=lambda card: None, text_chunk=text_chunk, shots=shots,
          **SHOW.use(A),
          ball_chunk=ball_chunk, ball_pixels=ball_pixels, ball_palette=ball_palette, second_ball=second_ball, flip_store6=flip_store6, pose_boxes=pose_boxes, pose_boxes6=pose_boxes6,
          cast_chunk=lambda: cast()[0], vga_behind=lambda: turn()[0], _ball=lambda: (None, _Poles()), POLE0=tuple(ball_()["start"]))
    return F


if __name__ == "__main__":
    describe()
    if "--report" in sys.argv:
        f = sprites("vga")
        print("ffsurf: the flippers' store %d of 8,560 addresses, %d beside the compose buffer; the turns' pairs %d and %d" % (
            _P["store"], sum(len(r) for v in _P["side"].values() for r in v) // 4, sum(map(N.size, f[4:6])), sum(map(N.size, f[6:8]))))
        cast()
        print("\n".join("ffsurf: the cast:" + v for v in _P["castcut"] + _P["castsaid"]))
        print("ffsurf: the loose things %d bytes behind the ball's; the ball's chunk %d, the colours' %d" % (len(SC.loose_block(art_()["sprites"], art_()["pal"], 0)[0]), len(ball_chunk("vga")), len(second_ball())))
        print("ffsurf: the colours %d bytes, the turning pairs %d; a CGA's poses %d, a Hercules's %d" % (
            len(pal_block()), len(turn()[0]), len(card_store("cga")[0]), len(card_store("herc")[0])))
    F.main()
