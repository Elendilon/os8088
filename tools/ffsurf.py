#!/usr/bin/env python3
"""Build EIGHT WAYS' table file, EIGHTWAY.FFT (docs/FLIPPER-SPEC.md 120).

    python3 tools/ffsurf.py -o build/EIGHTWAY.FFT [--report]

EIGHT WAYS' DESCRIPTION for tools/fftable.py, which builds the file, on tools/ffesc.py's
terms: every name here that fftable.py has too stands in its place (fftable.use).

Where each thing comes from (under docs/plans/floppy-flipper/):
  the VGA's plate   surf/out/eightways-vga.json (surf/trial/trial.py, FLIPPER-SPEC 126): the
                    picture with every place a colour moves in, the runs and the waves'
                    pictures; and of surf/out/eightways.json the looks, the low end's runs
                    and the eight flippers' poses
  the small cards'  surf/cards/out/: the two plates, the flippers' strips, a CGA's moods
  the model         surf/model/: osim.py build_constants(rate, table), eightways.table.*
  the ball          surf/ball/out/ (BALL below; surf/ball/SBALL.md)
  the show          tools/ffsurfshow.py: what it says and plays, attract, the help pages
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
import ffsurfc as CARD                             # noqa: E402  (its cast on a CGA and a Hercules)
import ffsurfshow as SHOW                          # noqa: E402  (what it says and plays)
import ffspout as SP                               # noqa: E402  (the whale's column on a VGA)
import ffsurfcast as SC                            # noqa: E402  (who stands about in it, and what goes about: the VGA's)

SELF = sys.modules[__name__]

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
# WHAT STANDS IN ONE PLACE in the low end is painted on the VGA's plate as a game begins with it, as the small cards' plates have it. In the top end nobody is written: they are colours
CAST = ("clam-open", "moray-out", "wreckfin", "bill-fin", "boy-fin")
CARDPOSE = {5: ("down2", "down1", "rest", "up1", "up2"), "up": ("rest", "up1", "up2", "bare"), "down": ("rest", "down1", "down2", "bare")}
WATER = (255, 255, 255), (150, 220, 240), (60, 160, 210)                        # the whale's column: the plate's nearest to these, in each light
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
    if m.THIEVES:
        bad.append("a gull that is a thief: the port has none of its flight")
    if [list(p) for p in model()[2].olayout.layout()["gulls"]["places"]] != [list(p) for p in art_()["places"]]:
        bad.append("the gulls' places, and the painted ones")
    if m.NEED != [2, 2, 2, 1, 1, 1] or m.MANY != A["FFOC_MANY"] or m.SCORE_MAX != A["FFOC_SCOREMAX"]:
        bad.append("NEED, MANY or SCORE_MAX")
    if (t["cols"], t["rows"], t["reg_cols"], t["reg_rows"], t["cell"]) != (160, LINES // 2, 80, LINES // 4, [2, 2]) or t["patches"]:
        bad.append("the grid")
    if [f["name"] for f in t["flippers"]] != [n for n, _ in FINS]:
        bad.append("the flippers' order")
    if (A["FFIN_SIZE"], A["FFIB_SIZE"], len(t["diver"]["pts"])) != (40, 10, 6):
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
    dry = [q for q in things["PUFF"] if not q.startswith("jet")]       # (a VGA's spout is a column of its own: ffspout.py)
    bad = [n for n, a, b in (("a box or a pose", lines("FFOXB"), [[k] + up(v) for k, v in oc.POSES.items()]), ("a loose thing's picture", lines("FFOGS"), [[k] + up(things[k]) for k in
           ("GULL", "DIVER", "SHOAL", "BOTTLE")] + [["PUFF"] + up(dry), ["PUFF"] + up(things["PUFF"])]), ("a timer", lines("FFOTS")[0], up(oc.TIMERS)),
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
    for n in ("GO", "GO_R", "FLY", "FLY_X", "FLY_A", "FLY_B", "FLY_RA", "FLY_RB", "HOME", "HOME_R", "K_THIEF"):       # (the thief's flight: model_check has it that none goes)
        k.pop(n)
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
    vals = dict(FIN=fin, FINB=b"".join(d(a) + d(b) + bytes([2 * i, 2 * j]) for (a, b), (i, j) in zip(S.BAND, S.BANDS)), TURN=turn()[1],
                WET0=d(t["wet0"]), WETH=w(t["wet1"] - t["wet0"]), GONDOLA=at((t["gondola"]["x"], t["gondola"]["y"])), GONDOLA_R=w(t["gondola"]["r"]),
                MORAY=at((t["moray"]["x"], t["moray"]["y"])), MORAY_R=w(t["moray"]["r"]), GULL_R=w(t["gull_r"]), DIVER_R=w(t["diver"]["r"]),
                EDGE=at(t["edge"]), DUNK=at(t["dunk"]), BREATH=d(t["breath"]), GULLP=b"".join(w(v) for p in t["gulls"] for v in p), RIDES=at(t["rides"][0]) + at(t["rides"][1]),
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
    px = np.frombuffer(s.get("raw") or b64(s["px"]), np.uint8).reshape(s["h"], s["w"])[y - s["y"]:, x - s["x"]:]
    win = pic[y:y + px.shape[0], x:x + px.shape[1]]
    px = px[:win.shape[0], :win.shape[1]]
    win[px != 0] = px[px != 0]


def art_():
    """The plate, the palette, the runs, the looks, the waves."""
    if "art" not in _P:
        import numpy as np
        d = json.loads((SURF / "out/eightways.json").read_text())
        v = json.loads((SURF / "out/eightways-vga.json").read_text())
        i = np.frombuffer(zlib.decompress(b64(v["idx"])), np.uint8).reshape(LINES, 320).copy()
        for x, y in DISPLAYS:                      # (the preview's words are painted in the glass: dark dots)
            i[y:y + 48, x:x + 128] = 80
        bare = i.copy()
        x0, y0, x1, y1 = v["ladbox"]               # (the boy's own pictures are the trial's)
        d["sprites"].update({"lad-" + n: dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0, raw=b64(p)) for n, p in v["lads"].items()})
        x0, y0, x1, y1 = v["footbox"]              # (and his second fin, for the plate has him with one)
        d["sprites"]["boy-fin"] = dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0, raw=b64(v["foot"]))
        d["sprites"].update(v["idle"])
        assert not np.isin(i, list(SC.FRY)).any(), "the plate is painted in the shoal's colours"
        for n in CAST:
            put_on(i, dict(d["sprites"], **SC.held(d["sprites"]))[n])
        assert not ((i[200:424] >= 192) | ((i[200:424] >= 48) & (i[200:424] < 64))).any(), "an end's colours are used between the ends"
        assert not ((i >= 64) & (i < 80)).any(), "the ball's colours are used by the plate"
        pal = np.frombuffer(b64(v["pal"]), np.uint8).reshape(-1, 3)
        low = {r["name"]: dict(r, frames=[b64(f) for f in r["frames"]], **{k: b64(r[k]) for k in ("on", "off") if k in r}) for r in d["runs"] if r.get("zone") == "low"}
        # (the runs of both ends and of the top as the trial has them; beside each its looks', a wave's and a splash's pictures with as many entries)
        zone = dict(prop="top", bulbs="top", gulllamp="top")
        runs = dict(low, **{n: dict(name=n, start=r["at"], n=r["n"], zone=zone.get(n), ms=r["ms"], frames=[b64(f) for f in r["frames"]], **{k: b64(r[k]) for k in ("on", "off") if k in r})
                            for n, r in v["runs"].items()})
        looks = {}
        for s in d["scenes"]:
            q = {n: ([b64(f) for f in w["frames"]], w["ms"]) for n, w in s["runs"].items() if n in low or n == "skin"}
            q.update({n: ([b64(f) for f in m[s["id"]]["frames"]], m[s["id"]]["ms"]) for n, m in v["more"].items() if s["id"] in m})
            looks[s["id"]] = dict(art=s["art"] and b64(s["art"]), low=s["art_low"] and b64(s["art_low"]), runs=q)
        waves = {w: {n: [b64(f) for f in m["wave-" + w]["frames"]] for n, m in v["more"].items()} for w in ("small", "big")}
        assert all(len(f) == here("FFON_WAVE") for q in waves.values() for f in q.values())
        ev = lambda e, n: [b64(f) for f in next(q for q in d["events"] if q["id"] == e)["runs"][n]["frames"]]      # noqa: E731
        N = here("FFON_FEEL")
        feels = [f for e in MOODS for f in ev(e, "skin")[:14:14 // N]]       # (a tenth each: the stripes go by at the page's pace, every second picture)
        splash = {n: [b64(v["more"][n]["splash"]["frames"][k]) for k in ks] for n, ks in (("current", (0, 2, 5)), ("under", (0, 1, 2)))}
        assert here("FFON_SPLASH") == 3 and len(feels) == 3 * N
        x0, y0, x1, y1 = v["mbox"]
        assert list(v["mouths"]) == "wry smile grin o grit puff flat".split()                       # (ffocv.inc FFOVM_*)
        mouths = {n: np.frombuffer(b64(m), np.uint8).reshape(y1 - y0, x1 - x0) for n, m in v["mouths"].items()}
        _P["art"] = dict(idx=i, bare=bare, pal=pal, runs=runs, looks=looks, waves=waves, feels=feels, splash=splash, low=b64(d["low_art"])[:48], sprites=d["sprites"], mbox=v["mbox"], mouths=mouths,
                         states=v["states"], places=v["places"], flat=v["flat"], crest=v["crest"], at=dict(eyes=v["eyes"], birds=v["birds"], pelican=v["pelican"]))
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
        assert all((poses[n][2] == plate).all() for n, _ in FINS[:OWN])
        _P["fins"] = plate, poses
    return _P["fins"]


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
    """The eight flippers in bands on the VGA (fffins.py); on the others the cast's boxes and the loose things behind them (ffsurfc.py)."""
    key = "sprites", card
    if key in _P:
        return _P[key]
    if card != "vga":
        _P[key] = CARD.sprites(SELF, card)
        return _P[key]
    plate, poses = picture()
    f = _P[key] = [dict(N.fin(n, poses[n], plate, MOST), drv=("FLIP", i), cls="MUST") for i, (n, _) in enumerate(FINS)]
    room = 65536 // 80 * 80 - F.FLIP_STORE * 80
    strips = [((LINES + r) * 80 + c, n) for c, r, n in SC.strips()]            # (what the loose things' cells leave)
    _P["side"] = N.beside(f[:-TURNS], N.laid(f, TURNS)[1] - room, strips, F.FLIP_STORE * 80)
    _P["at"], _P["store"] = N.laid(f, TURNS)
    assert _P["store"] <= room
    return f


def flip_store(card):
    if card != "vga":
        return CARD.store(SELF, card)[0]["pose"]
    f = sprites("vga")
    b = b"".join(r for q in f[:-TURNS] for r in N.kept(q)) + N.flat([r for q in f[-TURNS // 2:] for r in N.kept(q)])
    b += bytes(-len(b) % 320)
    return [b[i:i + 320] for i in range(0, len(b), 320)]


def flip_store6():
    return CARD.store(SELF, "herc")[0]["map"]


def behind_picture(card):
    part, _, _, _, boxes = CARD.store(SELF, card)
    return part["img"], boxes["img"]


def pose_boxes(card):
    return CARD.store(SELF, card)[4]["pose"]


def pose_boxes6():
    return CARD.store(SELF, "herc")[4]["map"]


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
    return N.runs(f[4:6])[0] + N.runs(f[6:8])[0], N.turn_list(f[4:6], f[6:8], base, F.FLIP_STORE * 80 + _P["at"][4])


def second_ball():
    """What lies in the VGA's second ball's segment: the colours, and some of the loose things' pictures (FFLP_LIT)."""
    stand()
    b = pal_block()
    b += SC.loose_block(art_()["sprites"], art_()["pal"], 0, 0, len(b), 0)[4]
    assert len(b) <= 0xFB00, "the colours are %d bytes" % len(b)
    return b


def behind_regions():
    """What a VGA has behind the regions grid, in its claim: the turning pairs' runs, and the pictures of who stands (FFLP_THERE)."""
    stand()
    b, at = turn()[0], 80 * (LINES // 4)
    return b + SC.loose_block(art_()["sprites"], art_()["pal"], 0, at + len(b), 0, 0)[3]


def clips_len():
    return len(SHOW.clip_blob())


def behind_clips():
    """...and what it has behind the clips (FFLP_CLIPS), and the spout's block (ffspout.py) behind that."""
    stand()
    b = SC.loose_block(art_()["sprites"], art_()["pal"], 0, 0, 0, clips_len())[5]
    b += bytes(clips_len() + len(b) & 1)
    _P["spout"] = clips_len() + len(b)
    plate, poses = picture()
    c, r = SC.TILE[:2]
    way = model()[0].ways(140)
    lines = lambda p: [(161, 618)] + [(x / 64, y / 64 / 1.2) for _, x, y, _ in way[p]]                       # noqa: E731    (64ths of a square unit)
    names = [n for n, _ in FINS][SP.FIN0:SP.FIN0 + SP.NFIN]
    return b + SP.block((LINES + r) * 80 + c, SC.near(art_()["pal"], 255, 255, 255), plate, [poses[n] for n in names], [lines(A["FFOP_SPOUTL"]), lines(A["FFOP_SPOUTR"])],
                        [((LINES + r) * 80 + c, w, h) for c, r, w, h in (SC.CELL, SC.SAVE["PEEK"], SC.SAVE["PUFF"])], ball_pixels("vga")[1])


def used():
    """The addresses that are a flipper's or a display's."""
    import numpy as np
    m = np.zeros((LINES, 80), bool)
    for f in sprites("vga"):
        for q in [f["clean"]] + f["bands"]:
            for y0, y1, x0, x1 in q:
                m[f["y"] + y0:f["y"] + y1, f["x"] + x0:f["x"] + x1] = True
    for x, y in DISPLAYS:
        m[y:y + 48, x // 4:x // 4 + 32] = True
    return m


def stand():
    """(his mouth's pictures, the boxes): what stands in one place and is drawn, whole (tools/ffsurfcast.py). A mouth writes the addresses that any two of them have another, and none of an eye's
    entries, which are colours."""
    if "stand" not in _P:
        import numpy as np
        a, u = art_(), used()
        x0, y0, x1, y1 = a["mbox"]
        left = x0 // 4 * 4
        pad = ((0, 0), (x0 - left, -x1 % 4))
        m = [np.pad(p, pad) for p in a["mouths"].values()]
        t = np.stack(m)
        differs = np.repeat((t != t[0]).any(0).reshape(y1 - y0, -1, 4).any(2), 4, 1)
        assert not (differs.reshape(y1 - y0, -1, 4).any(2) & u[y0:y1, left // 4:(x1 + 3) // 4]).any(), "his mouth is in a flipper's place"
        _P["mouth"] = left, y0
        ground = a["bare"].copy()
        ground[a["idx"] != a["bare"]] = a["bare"][a["idx"] != a["bare"]]
        _P["stand"] = [np.where(differs & (p != 0), p, SC.HOLE).astype(np.uint8) for p in m], SC.boxes(ground, a["sprites"], a["pal"], u)
        SC.pictures(a["sprites"], a["pal"], _P["stand"])
    return _P["stand"]


def place_check():
    """What apps/flipper/ffocv.inc repeats of how large the loose things are: refused when one has grown out of it."""
    src = (ROOT / "apps/flipper/ffocv.inc").read_text()

    def table(name):
        out = []
        for ln in src[src.index("\n" + name + ":") + 1:].split("\n")[1:]:
            if not re.match(r"\s+d[bw] ", ln):
                return out
            out += [int(v) for v in ln.split(";")[0].split(None, 1)[1].split(",")]
    h = table("ffov_halves")
    a = art_()
    mouths, boxes = stand()
    pics = SC.pictures(a["sprites"], a["pal"])
    for i, n in enumerate(SC.SLOTS[:5]):
        for k in range(*SC.SPAN[n]):
            (ph, pw), (_, hx, hy) = SC.drawn(k, a["sprites"], a["pal"]).shape, pics[k]
            if max(hx, pw - hx) + 2 > h[2 * i] or max(hy, ph - hy) > h[2 * i + 1]:
                raise SystemExit("ffsurf: picture %d is larger than ffocv.inc's ffov_halves has it for %s" % (k, n))
    at, want = SC.FIRST["BOX"], []
    for n, x, y, p, _ in boxes:
        want += [x, y, at - (n in SC.OVER), y + p[0].shape[0]]        # (what lies over another box has its pictures from 1)
        at += len(p)
    if table("ffov_boxat") != want:
        raise SystemExit("ffsurf: the boxes stand at %s (x, line, first picture, last line and 1) and ffocv.inc has %s" % (want, table("ffov_boxat")))
    src = (ROOT / "apps/flipper/ffocv.inc").read_text()
    names = {k: int(v) for k, v in re.findall(r"^(FFOVP_\w+|FFOV_MOUTH[XY])\s+equ (\d+)", src, re.M)}
    ours = dict({"FFOVP_" + k: v for k, v in SC.FIRST.items()}, FFOV_MOUTHX=_P["mouth"][0], FFOV_MOUTHY=_P["mouth"][1])
    if names != ours:
        raise SystemExit("ffsurf: ffocv.inc has its pictures at %s, and they are at %s" % (names, ours))


def flip_chunk(card, store):
    """FFC_FLIP (FLIPPER-SPEC 13, 80, 119.4); on the VGA two sprites a loose thing behind the flippers', which have no poses (81)."""
    if card != "vga":
        return CARD.flip_chunk(SELF, card, F.BEHIND[card])
    fl = sprites(card)
    nspr = NFL + (2 * len(SC.SLOTS) if card == "vga" else 0)
    b = bytearray(A["FFJ_FLIP"] + nspr * A["FFJF_SIZE"])
    for i, f in enumerate(fl):
        struct.pack_into("<HHHHHH", b, A["FFJ_FLIP"] + i * A["FFJF_SIZE"], f["x"], f["y"], f["w"], f["h"], 0, len(b))
        b += N.record(f, _P["at"][i])
    b += bytes(len(b) & 1)
    for i in range(NFL, nspr):                     # (their lines, for a pose nobody asks for: the first one's)
        struct.pack_into("<HHHHHH", b, A["FFJ_FLIP"] + i * A["FFJF_SIZE"], 0, 0, 1, 1, 0, A["FFJ_FLIP"] + nspr * A["FFJF_SIZE"])
    struct.pack_into("<HHHHH", b, 0, NPOSE, store, nspr, 0, 1)
    struct.pack_into("<H", b, A["FFJ_FLS"], len(b))
    bk = bytearray(A["FFBK_SIZE"])
    struct.pack_into("<BBH", bk, 0, NFL, MOST | TURNS << 4, 1 + AWAY)          # (the plate is the turning four's pose AWAY)
    struct.pack_into("<H", bk, A["FFBK_PAL"], 0xFFFF)                           # (ffvsplit.inc: the block is in FFL_BALL1's segment)
    place_check()
    ball_chunk(card)
    los = len(b) + len(bk)
    struct.pack_into("<H", bk, A["FFBK_LOOSE"], los)
    behind_clips()
    bk += SC.loose_records(NFL, LINES, _P["loose"], _P["spout"])(los)
    bk += bytes(len(b) + len(bk) & 1)
    struct.pack_into("<H", bk, A["FFBK_PLAY"], len(b) + len(bk))                # (the module keeps none of what is behind)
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
CYCLERUNS = ["kelp", "anemone", "glow", "prop"]                                 # by the module's clock: FFO_WAKE has a bit for each
STATERUNS = ["skin", "skin2", "current", "sea", "under", "eye", "birds", "birds2", "pelican", "eyes", "jetl", "jet", "jett", "fish", "fish2"]      # ffocp.inc FFOS_*
FIRST = dict(skin=4, skin2=12, birds=4, birds2=12, pelican=4, eyes=4, jetl=4, jet=12, jett=12, fish=4, fish2=12)             # FFZU_FIRST, FFZU_PAIR: a reaction goes before all that turns by itself, and a thing of two groups in one window
LOOKS = ["noon", "gold", "deep", "noon", "noon"]                                # ffocp.inc FFOK_*, and two that nobody asks for
MOODS = ["blush", "white", "hunt"]                                             # ffocc.inc FFOFE_*, from 1
six = E.six


def runs_by_name():
    """The picture's runs; his skin, 35 colours, as two: a group is 24 at most."""
    if "runs" not in _P:
        r = dict(art_()["runs"])
        r["skin2"] = dict(r["skin"], start=r["skin"]["start"] + 24, n=11)
        r["skin"] = dict(r["skin"], n=24)
        at = art_()["at"]                          # (and what of the top end stands by the state: birds of two phases a group, the pelican; his eyes are both ends')
        for n, a, k, z in (("birds", at["birds"], 14, "top"), ("birds2", at["birds"] + 14, 14, "top"), ("pelican", at["pelican"], 18, "top"), ("eyes", at["eyes"], 19, None)):
            r[n] = dict(name=n, start=a, n=k, zone=z, ms=0, frames=None)
        for n, a, k, z in (("jet", SP.ENTRIES[0], 1, None), ("jetl", SP.ENTRIES[1], 2, "low"), ("jett", SP.ENTRIES[1], 2, "top")):      # (the whale's column: three that nobody else has)
            r[n] = dict(name=n, start=a, n=k, zone=z, ms=0, frames=None)
        for n, a in zip(("fish", "fish2"), SC.FRY):  # (two of the art's 48 that nothing is painted in)
            r[n] = dict(name=n, start=a, n=1, zone=None, ms=0, frames=None)
        _P["runs"] = r
    return _P["runs"]


def look_pal(look):
    s = art_()["looks"][look]
    return s["art"] or art_()["pal"][:64].tobytes()


def by_state(name, look):
    """The pictures of what stands by the state, in ffocv.inc's order: the birds' (a phase and its wings; the last, none there), the pelican's (a puff and an eye), his eyes' (open and shocked, six
    places each; then lids of his skin's colour, FFON_LIDS a kind: half shut on the ball's side three, and shut)."""
    a = art_()
    pal = look_pal(look)
    at = lambda e: tuple(pal[3 * e:3 * e + 3])                                      # noqa: E731
    if name in ("birds", "birds2"):
        o = 0 if name == "birds" else 2
        q = a["states"]["birds"]
        return [painted(q[2 * (p + o) + w][7 * o:][:14], at(a["flat"])) for p in (0, 1) for w in (0, 1)] + [painted(["x"] * 14, at(a["flat"]))]
    if name == "pelican":
        return [painted(q, at(a["crest"])) for q in a["states"]["pelican"]]
    if name.startswith("jet"):                     # the water of the whale's column: foam, spray and deep in the light that is on, by turns
        lit = [bytes(pal[3 * e:3 * e + 3]) for e in (SC.near(a["pal"], *c) for c in WATER)]
        return [b"".join(lit[(i + k) % 3] for i in ((0,) if name == "jet" else (1, 2))) for k in range(3)]
    if name in ("fish", "fish2"):                  # as it swims; struck; and to the water's colour
        e, water, hit = runs_by_name()[name]["start"], at(FISHWATER), [FISHHIT[k][name == "fish2"] for k in (0, 1, 0, 1, 1)]
        hit.append(FISHHIT[2][name == "fish2"])   # (by way of a light water, or gold to blue is mud between them)
        return [fishcalm(pal, e)] + [bytes(c) for c in hit] + [bytes(round(u + (v - u) * k / 4) for u, v in zip(hit[-1], water)) for k in range(1, 5)]
    fixed = [painted(q, None) for q in a["states"]["eyes"]]
    assert len(fixed) == here("FFON_EYES")
    return fixed + [f for q in frames("skin", look)[::2] for f in lids(q)]


FISHWATER = 37                                      # (the deep water's entry)
FISHHIT = ((255, 255, 255), (255, 240, 170)), ((255, 214, 64), (240, 142, 24)), ((170, 238, 240), (92, 190, 216))


def fishcalm(pal, e):
    """What one of the shoal's entries is while it swims: between the two of the art it stands for."""
    q = [pal[3 * k:3 * k + 3] for k in SC.FRY[e]]
    return bytes((u + v + 1) // 2 for u, v in zip(*q))


def painted(q, x):
    """A state's colours, with x for those the look, or his mood, has the say of (trial.py game())."""
    return bytes(v for c in q for v in (x if c == "x" else c))


def lids(skin):
    """His eyes half shut, looking down left, down and down right, and shut, with his skin as `skin` has it."""
    v = [painted(q, tuple(skin[3:6])) for q in art_()["states"]["lids"]]
    assert len(v) == here("FFON_LIDS")
    return v


def ms(name, look):
    s = art_()["looks"][look]["runs"].get(name.rstrip("2"))
    return s[1] if s else runs_by_name()[name]["ms"]


def frames(name, look):
    """A run's pictures in a look (a half of his skin's cut out of the whole)."""
    if runs_by_name()[name]["frames"] is None:
        return by_state(name, look)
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
    if name == "eyes":
        return [v for f in a["feels"] for v in lids(f)]
    return a["waves"]["small"].get(name, []) + a["waves"]["big"].get(name, []) + a["splash"].get(name, [])


def look_art(look):
    """The 80 colours of a look's art: its 64, then its sixteen of the low end."""
    s = art_()["looks"][look]
    top = bytearray(s["art"][:192] if s["art"] else art_()["pal"][:64].tobytes())
    for e in SC.FRY:
        top[3 * e:3 * e + 3] = fishcalm(top, e)
    return bytes(top) + (s["low"][:48] if s["low"] else art_()["low"])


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
    groups += [(q["start"], q["n"], end(q) | FIRST.get(STATERUNS[i], 0), 1) if q else (0, 0, 0, 1) for i, q in
               zip(range(-len(STATERUNS), A["FFZ_NST"]), states)]
    assert len(groups) == A["FFZ_NG"] and all(n <= 24 and f < 128 for _, n, _, f in groups)
    for z in ("low", "top"):                       # an end's groups are its bank, every entry once
        own = sorted(e for s, n, q, _ in groups if q & 3 == END[z] for e in range(s, s + n))
        assert own == [*range(48, 64), *range(192, 256)], "the end %s does not say what every entry of its bank is" % z
    both = [e for s, n, q, _ in groups if not q & 3 for e in range(s, s + n)]
    assert sorted(both) == sorted([*set(both), *SC.FRY]) and max(both) < 192   # (the shoal's two are the art's as well, which has them as it swims)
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
        stand()
        more, _P["loose"], *_ = SC.loose_block(art_()["sprites"], art_()["pal"], len(b), 80 * (LINES // 4) + len(turn()[0]), len(pal_block()), clips_len())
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
    import numpy as np
    a = art_()
    pal = a["pal"].copy()                          # (what moves is colours, and the plate's own are nobody's: his eyes were water)
    for name, k in (("eyes", 4), ("birds", 0), ("birds2", here("FFON_NOBIRD"))):      # (he looks out of the picture, and three gulls)
        v = np.frombuffer(by_state(name, LOOKS[0])[k], np.uint8).reshape(-1, 3)
        pal[runs_by_name()[name]["start"]:][:len(v)] = v
    im = Image.fromarray(pal[picture()[0]])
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
    F.use(A=A, TABLE=dict(name=b"EIGHT WAYS", code=dict(vga="ffocvga", cga="ffoc", herc="ffoc"), notilt=True), NEEDKB=dict(vga=366, cga=316, herc=361), LINES=LINES, HROWS=HROWS,
          SIDE_Y=LINES, FLIP_STORE=LINES + F.SIDE_H, NPOSE=NPOSE, DISPLAYS=DISPLAYS, CYCLES=[], with_changes=lambda c: c,
          simmods=lambda: (model()[0].ffsim, model()[1]), sim=sim, model_check=model_check, konst_chunk=konst_chunk, props_chunk=props_chunk, coll_chunks=coll_chunks, art=art,
          sprites=sprites, vga_side_rows=vga_side_rows, flip_store=flip_store, flip_chunk=flip_chunk, cover_bits=lambda card: None, text_chunk=text_chunk, shots=shots,
          **SHOW.use(A),
          ball_chunk=ball_chunk, ball_pixels=ball_pixels, ball_palette=ball_palette, second_ball=second_ball, flip_store6=flip_store6, pose_boxes=pose_boxes, pose_boxes6=pose_boxes6, behind_picture=behind_picture,
          vga_behind=behind_regions, vga_clips=behind_clips, _ball=lambda: (None, _Poles()), POLE0=tuple(ball_()["start"]))
    return F


if __name__ == "__main__":
    describe()
    if "--report" in sys.argv:
        f = sprites("vga")
        print("ffsurf: the flippers' store %d of 8,560 addresses, %d beside the compose buffer; the turns' pairs %d and %d" % (
            _P["store"], sum(len(r) for v in _P["side"].values() for r in v) // 4, sum(map(N.size, f[4:6])), sum(map(N.size, f[6:8]))))
        print("ffsurf: what stands and is drawn: a mouth %s addresses; %s" % ("/".join(str(int((p != SC.HOLE).reshape(-1, 4).any(1).sum())) for p in stand()[0]), "; ".join("%s %d by %d, %d%s" % (
            n.lower(), p[0].shape[1] // 4, p[0].shape[0], (p[0] != SC.HOLE).reshape(-1, 4).any(1).sum(), ", %d cut for a flipper" % cut if cut else "") for n, _, _, p, cut in stand()[1])))
        clocks = SC.loose_block(art_()["sprites"], art_()["pal"], 0, 0, 0, 0)[2]
        print("ffsurf: thousand clocks to draw: " + "; ".join("%s %s" % (n.lower(), " ".join("%d" % round(c / 1000) for c in clocks[a:b])) for n, (a, b) in SC.SPAN.items()))
        print("ffsurf: the loose things %d bytes behind the ball's; the ball's chunk %d, the colours' %d, behind the regions %d, the clips %d" % (len(SC.loose_block(art_()["sprites"], art_()["pal"], 0, 0, 0, 0)[0]), len(ball_chunk("vga")), len(second_ball()), len(behind_regions()), clips_len() + len(behind_clips())))
        print("ffsurf: the colours %d bytes, the turning pairs %d; a CGA's poses %d, a Hercules's %d" % (
            len(pal_block()), len(turn()[0]), *(sum(map(len, CARD.store(SELF, c)[0].values())) for c in ("cga", "herc"))))
    F.main()
