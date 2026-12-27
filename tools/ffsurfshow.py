#!/usr/bin/env python3
"""EIGHT WAYS' SHOW for its table file: the displays' pages and clips, the bank and the songs, attract, the help pages
(docs/FLIPPER-SPEC.md 120.11 to 120.14). tools/ffescshow.py's form, and what it shares with it is that file's.

    from ffsurfshow import use              tools/ffsurf.py puts these in fftable's place
    python3 tools/ffsurfshow.py --selfcheck the pages against their own drawings (surf/clips/owords.py's), the sizes, and that no song can be played
                                            in a dress it has not got
    python3 tools/ffsurfshow.py --report    what each part takes

Where each thing comes from (under docs/plans/floppy-flipper/surf/):
  the pages, the clips  clips/owords.json, clips/*.json
  the sound             music/osfx.py, omusic.py, bank.bmb, *.bmu, sfx.map
  attract               oshow.py
  the help pages        ohelp.py
The numbers all of them go by are apps/flipper/ffocb.inc's.
"""
import importlib.util
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import ffescshow as E                              # noqa: E402

DIR = ROOT / "docs/plans/floppy-flipper/surf"
_M = {}
N = E.numbers("ffocb.inc")
PAGE_ORDER = N["FFWP_ORDER"]
PAGE_VALUES = {k[5:]: v for k, v in N.items() if k.startswith("FFWV_")}


def module(name, path):
    """A module of the design's, by its path (each loads its own neighbours)."""
    if name not in _M:
        spec = importlib.util.spec_from_file_location(name, DIR / path)
        _M[name] = m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
    return _M[name]


# --------------------------------------------------------------------------
# the displays
# --------------------------------------------------------------------------
CLIPS = ["gondola", "hang", "sunset", "spout", "gold", "pearl", "scoop", "hook", "flat", "gameover"]     # FFOH_* less one


def scenes():
    return json.loads((DIR / "clips/owords.json").read_text())


def pages_blob():
    import ffpages
    d = scenes()
    if set(d["values"]) != set(PAGE_VALUES):
        raise SystemExit("ffsurfshow: ffocb.inc's FFWV_* and owords.json's values differ in %s" % sorted(set(d["values"]) ^ set(PAGE_VALUES)))
    return ffpages.pack(d, PAGE_ORDER, PAGE_VALUES, dict(d["widest"]), constant=tuple(d["constant"]), both={})


def clip_blob(card=None):
    import ffdmd
    blob, clips = ffdmd.build([DIR / "clips" / (n + ".json") for n in CLIPS], quiet=True)
    assert all(m["fps"] == 12 for m, _, _ in clips)
    if [_M["A"]["FFOH_" + n.upper()] for n in CLIPS] != list(range(1, len(CLIPS) + 1)):
        raise SystemExit("ffsurfshow: the clips are not in FFOH_*'s order")
    assert struct.unpack_from("<H", blob, 4)[0] == len(blob)
    return blob + pages_blob()                     # (ffpages.inc finds them by the clips' own length)


# --------------------------------------------------------------------------
# the sound
# --------------------------------------------------------------------------
KEYS = ("KEY_LEFT", "KEY_RIGHT", "KEY_UP")         # FFSO_FLIPL, _FLIPR, _FLIPDN


def music():
    """-> (osfx.py, its bank, its songs, the bank's part, {song: its part}). A SONG THAT PLAYS HAS A DRESS FOR EACH VALUE [ffe_fit] IS EVER GIVEN, FFOZ_NFIT:
    the sequencer takes order table [fs_fit] unchecked, so one with fewer would play what lies behind it."""
    if "music" not in _M:
        k = module("osfx", "music/osfx.py")
        bank, songs, snd, parts = k.load()
        names = [s.id for s in songs]
        for n, name in (("TABLE", "eightfeet"), ("HANG", "thirdwave"), ("SUN", "sundayset")):
            i = N["FFOZ_" + n]
            if names[i] != name or len(songs[i].orders) != N["FFOZ_NFIT"] or not parts[name][11] & 4:
                raise SystemExit("ffsurfshow: %s is not song %d, or has not %d dresses" % (name, i, N["FFOZ_NFIT"]))
        if any(len(s.orders) != 1 or parts[s.id][11] & 4 for s in songs[3:]):
            raise SystemExit("ffsurfshow: a sting has two dresses")
        _M["music"] = k, bank, songs, snd, parts
    return _M["music"]


def clip_rows():
    """apps/flipper/ffocs.inc's FFOS_AT lines: the clips' own effects, [(clip, frame)]."""
    out = []
    for name, at in re.findall(r"^    FFOS_AT (\w+), ([\d, ]+)", (ROOT / "apps/flipper/ffocs.inc").read_text(), re.M):
        out += ["%s@%d" % (name.lower(), int(v)) for v in at.split(",")]
    return out


def sound():
    """What fftable.sound() returns, of surf/music: its bank and its songs behind the collision map, each on a paragraph; the events' effects and stings."""
    k, bank, songs, snd, parts = music()
    a = _M["A"]
    names = [s.id for s in songs]
    assert len(names) <= a["FFU_MAXSONG"] and len(names) <= a["FFUC_STOP"]
    base = 160 * 320                               # (640 lines: FLIPPER-SPEC 110)
    rider, where = bytearray(), []
    for blob in [snd] + [parts[n] for n in names]:
        rider += bytes(-len(rider) % 16)
        where.append(((base + len(rider)) // 16, (len(blob) + 15) // 16))
        rider += blob
    if base + len(rider) > 64000:                  # (the staging buffer of a CGA and a Hercules, fftable.stage: less than a segment)
        raise SystemExit("ffsurfshow: the music is %d bytes; there is room for %d behind the map" % (len(rider), 64000 - base))
    last, fxn = a["FFEV_LAST"], list(bank.sfx)
    evm, sfx, own = bytearray(b"\xff\xff" * (last + 1)), bytearray(b"\xff\x00" * (last + 1)), {}
    ours = dict(JACKPOT="JACKPOT_", DROP="DROP_", GAMEOVER="OVER")
    for name, no, fx, fam, prio, mus in k.load_map(bank):
        if no is not None and a.get("FFEV_" + ours.get(name, name)) != no:
            raise SystemExit("ffsurfshow: sfx.map's %s is not ffoca.inc's" % name)
        p = prio or (bank.sfx[fx].prio if fx else 0)
        words = dict(w.partition("=")[::2] for w in mus.split(","))
        wait = words.pop("after", None)
        if set(words) - {"sting", "cut", "back", "-"} or wait and fx:
            raise SystemExit("ffsurfshow: sfx.map's %s says %r" % (name, mus))    # (cut and back are the state's: ffocs.inc ffos_sound)
        if wait:                                   # (bit 6: when the channel is next idle)
            pair = bytes([fxn.index(wait), 0x40 | bank.sfx[wait].prio])
        elif fam is not None:                      # NAME<k>+: the first one's number less k; and one priority for all
            n, base_ = k.FAMILY[name], re.sub(r"\d+$", "", fx)
            run = [base_ + str(fam + i) for i in range(n)]
            if [fxn.index(r) for r in run] != list(range(fxn.index(fx), fxn.index(fx) + n)) or len({bank.sfx[r].prio for r in run}) != 1:
                raise SystemExit("ffsurfshow: %s's effects do not run on, or are not of one priority" % name)
            pair = bytes([fxn.index(fx) - fam, 0x80 | p])
        else:
            pair = bytes([fxn.index(fx), p]) if fx else b"\xff\x00"
        assert p <= 7, "a priority is three bits (ffabi.inc, FFE_FRAME)"
        if no is None:
            own[name] = pair if fam is None else b"".join(bytes([pair[0] + fam + i, p]) for i in range(k.FAMILY[name]))
            continue
        sfx[2 * no:2 * no + 2] = pair
        if "sting" in words:
            evm[2 * no] = names.index(words["sting"])
    order = KEYS + ("BREATH", "AIR", "EDGE", "LAST") + tuple(clip_rows())
    at = 0
    for n in order:
        want = dict(BREATH="FFOX_BREATH", AIR="FFOX_AIR", EDGE="FFOX_EDGE", LAST="FFOX_LAST").get(n)
        if n not in own or want and N[want] != at or n == order[7] and N["FFOX_CLIP"] != at:
            raise SystemExit("ffsurfshow: the effects no event makes: sfx.map has %s, ffocb.inc and ffocs.inc %s" % (list(own), order))
        at += len(own[n]) // 2
    if set(own) != set(order) or [n for n in own if "@" in n] != clip_rows():
        raise SystemExit("ffsurfshow: sfx.map's rows with no event are %s; the code has %s" % (sorted(own), order))
    sfx += b"".join(own[n] for n in order)
    mus = struct.pack("<HHHHHHHH", *where[0], len(songs), N["FFOZ_TABLE"], a["FFU_SONG"] + 4 * len(songs), 0, N["FFOZ_TABLE"], 0)
    mus += b"".join(struct.pack("<HH", *w) for w in where[1:]) + bytes(evm)
    return bytes(rider), mus, bytes(sfx), []


# --------------------------------------------------------------------------
# attract, and the help pages
# --------------------------------------------------------------------------
def attract_chunk():
    """FFC_ATTRACT (surf/oshow.py: its lamps' groups; its pages are pages like the others)."""
    o = module("oshow", "oshow.py")
    src = (ROOT / "apps/flipper/ffocq.inc").read_text()
    if re.search(r"^ffoq_pages: db ([^;]+)", src, re.M).group(1).split() != ["FFWP_%s%s" % (n.upper(), "," * (i + 1 < len(o.ATTRACT))) for i, n in enumerate(o.ATTRACT)]:
        raise SystemExit("ffsurfshow: ffocq.inc's pages of attract are not oshow.py's")
    if [N["FFOL_" + n] for n in ("FINS", "AIR", "BULBS", "GULLS", "N")] != [o.LAMPS.index(n) for n in ("fin0", "air0", "bulb0", "gull0")] + [len(o.LAMPS)]:
        raise SystemExit("ffsurfshow: ffocb.inc's lamps are not oshow.py's")
    return o.chunk()


def help_words():
    """The help pages (surf/ohelp.py)."""
    if not (DIR / "ohelp.py").exists():
        return None
    return module("ohelp", "ohelp.py").chunk()


def use(a):
    """The table's half of ffabi.inc, from tools/ffsurf.py -> what stands in fftable's place."""
    _M["A"] = a
    return dict(clip_blob=clip_blob, sound=sound, attract_chunk=attract_chunk, help_words=help_words)


def alone():
    """(run by itself: the table's half of ffabi.inc as tools/ffsurf.py hands it over)"""
    import fftable
    use(fftable.abi("ffoca.inc"))


def selfcheck():
    import ffpages
    sys.path.insert(0, str(DIR / "clips"))
    import sclips
    blob, d = pages_blob(), scenes()
    name = {v: k for k, v in PAGE_VALUES.items()}
    n = 0
    for i, pn in enumerate(PAGE_ORDER):
        p = next(q for q in d["pages"] if q["name"] == pn)
        for lit in (True, False):
            want = [[int(v) for v in row] for row in sclips.E.page_dots(p, lit, **p["example"])]
            if ffpages.draw(blob, i, lambda k: p["example"][name[k]], lit) != want:
                raise SystemExit("ffsurfshow: %s (lit %d) is not owords.py's" % (pn, lit))
            n += 1
    rider, _, _, _ = sound()
    print("ffsurfshow: %d pages in %d bytes, %d drawings as owords.py's; every song that plays has its %d dresses; the sound %d bytes; attract %d; help %d"
          % (len(PAGE_ORDER), len(blob), n, N["FFOZ_NFIT"], len(rider), len(attract_chunk()), len(help_words() or b"")))


if __name__ == "__main__":
    alone()
    if "--selfcheck" in sys.argv:
        selfcheck()
    elif "--report" in sys.argv:
        k_, bank_, songs_, snd_, parts_ = music()
        print("clips and pages %d (pages %d); bank %d; songs %s" % (
            len(clip_blob()), len(pages_blob()), len(snd_), {s.id: len(parts_[s.id]) for s in songs_}))
        print("attract %d, help %d" % (len(attract_chunk() or b""), len(help_words() or b"")))
