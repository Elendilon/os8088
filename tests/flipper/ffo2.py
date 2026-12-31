#!/usr/bin/env python3
"""EIGHT WAYS: the guest's physics and rules against its model, STEP FOR STEP (FLIPPER-SPEC 120.8).

docs/plans/floppy-flipper/surf/model/osim.py is the specification and apps/flipper/ffoc*.inc its port; this is
tests/flipper/ffs2.py for that table. One input script goes through both, and EVERY value of the model's snapshot
(osim.FIELDS, 114 with the step count) and the step's own events must be the same after EVERY step. No tolerance.

The scripts are otrace.py's own: 60,000 steps at 140 a second (VGA), 40,000 at 120 (CGA) and at 100 (Hercules),
games one after another. BETWEEN THEM they must meet every one of the 58 events, every state, hold and way a ball is
carried, and the rest of otrace.wanted(): a row that is asked for the whole of its card's is REFUSED when they do not.

    python3 tests/flipper/ffo2.py [vga|cga|herc ...] [--steps N]
    python3 tests/flipper/ffo2.py cga --cost     # what a step costs, by what is in it
    python3 tests/flipper/ffo2.py cga --late     # late frames of a replayed game, everything on
    ... --break FIELD                            # a word of the guest's changed once, to see it fail

FF_NOBUILD=1: build/fftest/eightvga360.img and eightcga360.img are there already.
"""
import argparse
import multiprocessing as mp
import os
import struct
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("OS88_BOOTCACHE", "0")
os.environ.setdefault("FF_TESTDIR", str(Path(__file__).resolve().parents[2] / "build/fftest"))
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
import os88marty as M      # noqa: E402
import os88ui              # noqa: E402
import ffe1                # noqa: E402
import ffsurf              # noqa: E402

T = ffsurf.describe()
OSIM, TAB, _ = ffsurf.model()
MODEL = ROOT / "docs/plans/floppy-flipper/surf/model"
B = Path(os.environ["FF_TESTDIR"])
IMGS = [B / "eightvga360.img", B / "eightcga360.img"]
RUNS = dict(vga=0, cga=1, herc=2)                   # which of otrace.RUNS
MACHINE = {"vga": "os8088_xt_vga", "cga": "os8088_5150_cga_gla", "herc": "os8088_5150_herc_gla"}


def build():
    if not os.environ.get("FF_NOBUILD"):
        subprocess.run(["make", "BUILD=%s" % B.relative_to(ROOT)] + (["FFTEST=1"] if "fftest" in B.name else []) + [str(i.relative_to(ROOT)) for i in IMGS],
                       cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    ffe1.B = B
    ffe1.OUT.mkdir(parents=True, exist_ok=True)


def boot(card, img=None):
    return os88ui.boot("build/os8088-360.img", apps=str(img or B / (ffe1.WAYS[card] + "360.img")), machine=MACHINE[card], quick=True)


class Game(ffe1.Game):
    TABLE = "ffoc"


def otrace():
    """The model's own recorder (it puts sim/ on the path, whose `fftable` is not ours)."""
    ours, path = sys.modules.pop("fftable"), list(sys.path)
    try:
        sys.path[:0] = [str(MODEL), str(ffsurf.F.PLAN / "sim")]
        import otrace as o
        return o
    finally:
        sys.path[:] = path
        sys.modules["fftable"] = ours


def met_by(run):
    o = otrace()
    return o.record(*o.RUNS[run], keep=False)[4]


def record(card, steps):
    """-> ([(seed, the inputs, [(snapshot, events) a step]) a game], what the script met)"""
    o = otrace()
    n, rate, seed = o.RUNS[RUNS[card]]
    n = steps or n
    assert rate == T.RATES[card]
    _, keys, snaps, events, met, begun = o.record(n, rate, seed)
    w, marks = len(snaps) // len(keys), begun + [(n, 0)]
    return [(s & 0xFFFF, keys[a:b], [(snaps[i * w:i * w + w], events[i]) for i in range(a, b)]) for (a, s), (b, _) in zip(marks, marks[1:]) if b > a], met


WIDE = {"x", "y", "score"}                          # dwords
OWN = {"fdown": "fin_down", "fon": "fin_on", "band": "fin_band"}        # bytes, fffin.inc's


def reader(g):
    """-> (a logged step's bytes, read(bytes, offset) -> (the snapshot as OSim.snapshot has it, words unsigned; the step count's low word; the events))"""
    at_, size = [], 0
    lst = struct.unpack("<24H", g.m.read(g.eat("ffo_tlist"), 48))
    for a, n in zip(lst[::2], lst[1::2]):
        if not n:
            break
        at_.append((a, n, size))
        size += n

    def where(name):
        for a, n, o in at_:
            if a <= g.e[name] < a + n:
                return o + g.e[name] - a
        raise KeyError(name)
    names = {"wave0": ("ffs_wave", 0), "wave1": ("ffs_wave", 1), "wavef0": ("ffs_wavef", 0), "wavef1": ("ffs_wavef", 1)}
    for base in ("gx", "gy", "blows", "toss_t"):
        names.update({base + str(i): ("ffs_" + base, i) for i in range(3)})
    names.update({"fp%d" % i: ("ffs_fp", i) for i in range(8)})
    plan = []
    for f in OSIM.FIELDS:
        if f == "fside":
            plan.append(("side", where("fin_side")))
        elif f in OWN:
            plan.append(("<B", where(OWN[f])))
        else:
            n, i = names.get(f, ("ffs_" + f, 0))
            plan.append(("<I" if f in WIDE else "<H", where(n) + 2 * i))
    U, t, nev, ev = struct.unpack_from, where("ffs_t"), where("ffs_nev"), where("ffs_ev")

    def read(b, o):
        snap = []
        for k, a in plan:
            if k == "side":
                snap.append(sum((s + 1) << 2 * i for i, s in enumerate(U("<8h", b, o + a))))
            else:
                snap.append(U(k, b, o + a)[0])
        n = U("<H", b, o + nev)[0] // 2
        return snap, U("<H", b, o + t)[0], list(U("<%dH" % min(n, 16), b, o + ev)), n
    return size, read


def begin(g, seed):
    """A new game, its chance from `seed`."""
    m = g.m
    m.pause()
    m.write(g.eat("ffo_seed"), struct.pack("<H", seed))
    m.write(g.eat("ffe_tn"), b"\0\0")
    m.write(g.eat("ffe_tgo"), b"\2")
    m.bp_exec()                                    # (off the stop it stands on, first)
    m.advance(cycles=60)
    m.bp_exec(g.eat("..@ffe_t_tbatch"))
    m.run()
    assert m.wait_stop(60) == "breakpoint", "the reset never ended"


def batches(g, keys, size):
    """The inputs through the guest, a batch at a time: yields (the first step's number, how many)."""
    m, room = g.m, min(200, (g.e["ffe_tab"] - g.e["ffe_tlog"] - 15) // size)
    for i in range(0, len(keys), room):
        chunk = keys[i:i + room]
        m.pause()
        m.write(g.eat("ffe_tin"), bytes(chunk))
        m.write(g.eat("ffe_tn"), struct.pack("<H", len(chunk)))
        m.write(g.eat("ffe_tgo"), b"\1")
        yield i, len(chunk)


def run_batch(g, end):
    m = g.m
    m.bp_exec()
    m.advance(cycles=60)
    m.bp_exec(end)
    m.run()
    assert m.wait_stop(120) == "breakpoint", "the batch never ended"


def trace(card, steps, spoil=None):
    if not steps:                                  # (the whole of it: then the three between them must meet everything)
        with mp.Pool(3) as p:
            seen = set().union(*p.map(met_by, range(3)))
        o = otrace()
        lost = o.missing(seen)
        kinds = sum(m[0] == "event" for m in seen if isinstance(m, tuple))
        want = sum(m[0] == "event" for m in o.wanted() if isinstance(m, tuple))          # (all there are, but the thief's while osim.THIEVES is 0)
        if lost or kinds != want:
            print("REFUSED: the three cards' scripts do not meet everything between them (%d of %d events): %s" % (kinds, want, ", ".join(lost)))
            return False
        print("the three cards' scripts between them meet all %d events and all %d things otrace.py asks for" % (kinds, len(o.wanted())))
    games, met = record(card, steps)
    done = 0
    with boot(card) as ui:
        g = Game(ui, card)
        g.start()
        m = g.m
        size, read = reader(g)
        end = g.eat("..@ffe_t_tbatch")
        mask = [0xFFFFFFFF if f in WIDE else 0xFFFF for f in OSIM.FIELDS]
        for seed, keys, want in games:
            begin(g, seed)
            for i, n in batches(g, keys, size):
                if spoil and i >= 2000:
                    a = g.eat("ffs_" + spoil)
                    m.write(a, struct.pack("<H", g.word(a) ^ 1))
                    print("     (BROKEN ON PURPOSE at step %d: %s)" % (i, spoil))
                    spoil = None
                run_batch(g, end)
                log = m.read(g.eat("ffe_tlog"), n * size)
                for j in range(n):
                    snap, t, ev, nev = read(log, j * size)
                    ws, we = want[i + j]
                    bad = [(f, a & k, b) for f, a, b, k in zip(OSIM.FIELDS, ws, snap, mask) if a & k != b]
                    bad += [("t", i + j + 1 & 0xFFFF, t)] if t != i + j + 1 & 0xFFFF else []
                    bad += [("events", [(OSIM.EV_NAMES.get(e >> 8), e & 255) for e in we], [(OSIM.EV_NAMES.get(e >> 8, e >> 8), e & 255) for e in ev])] if (
                        ev != we[:16] or nev != len(we)) else []
                    if bad:
                        print("  MISMATCH at step %d of the game from seed %d, %d compared (input %02x): %s" % (i + j, seed, done + j, keys[i + j], ", ".join(
                            "%s model %s guest %s" % f for f in bad)))
                        if i + j:
                            print("     the step before: %s\n     its events: %s" % (dict(zip(OSIM.FIELDS, want[i + j - 1][0])),
                                                                                     [(OSIM.EV_NAMES.get(e >> 8), e & 255) for e in want[i + j - 1][1]]))
                        return False
                done += n
    print("==== %s, %d steps a second: %d steps in %d game(s) compared, every one of %d values, the step count and the events: all matched; %d of the %d events here" % (
        card, T.RATES[card], done, len(games), len(OSIM.FIELDS), sum(m[0] == "event" for m in met if isinstance(m, tuple)), len(OSIM.EV)))
    return True


def kind(prev, S, ev):
    """What a step had in it, for --cost: the dearest of it."""
    F = dict(zip(OSIM.FIELDS, prev))
    G = dict(zip(OSIM.FIELDS, S))
    names = {OSIM.EV_NAMES[e >> 8] for e in ev}
    if F["state"] != OSIM.ST_PLAY:
        return "carried, held or waiting"
    if "FLIP" in names:
        return "a fin strikes"
    if names & {"GULL", "CAUGHT", "GONDOLA", "MORAY", "DIVER"}:
        return "a gull, the diver or a round thing hit"
    if names & {"PELICAN", "BOY", "BOAT", "BOOM", "EYE"}:
        return "a thing of the map hit"
    y6 = G["y"] >> 2
    if G["wet"] == 0 and any(abs(y6 - F["gy%d" % i]) < 17 * 64 and abs((G["x"] >> 2) - F["gx%d" % i]) < 17 * 64 for i in range(3)):
        return "a gull near"
    if G["wet"] == 1:
        return "at the surface"                    # (his own two fins lie in it: nearly all of it is in their band)
    return ("over the sea", "", "under it")[G["wet"]] + (", in a fin's band" if G["band"] else ", nothing near")


def cost(card, steps):
    """Clocks a step, by what is in it: the marks round the table's step, logged."""
    games, _ = record(card, steps or 12000)
    got = {}
    with boot(card) as ui:
        g = Game(ui, card)
        g.start()
        m = g.m
        size, _ = reader(g)
        marks = {g.eat("..@ffp_t_step0"): 0, g.eat("..@ffp_t_step1"): 1, g.eat("..@ffp_mv_hit"): 2}
        for seed, keys, want in games:
            begin(g, seed)
            for i, n in batches(g, keys, size):
                with M.bp_trace(m, *marks, log=True, cap=200000) as tr:
                    m.run()
                    while m.read(g.eat("ffe_tgo"), 1)[0] != 4:
                        m.advance(frames=1)
                j, t0, wall = i - 1, None, False
                for h in tr.hits:
                    k = marks.get(h["addr"])
                    if k == 0:
                        j, t0, wall = j + 1, h["cycles"], False
                    elif k == 2:
                        wall = True
                    elif k == 1 and t0 is not None and j:
                        c = kind(want[j - 1][0], *want[j])
                        if wall and ("nothing" in c or "band" in c or "surface" in c):
                            c = "a wall met"
                        got.setdefault(c, []).append(h["cycles"] - t0)
                        got.setdefault("every step", []).append(h["cycles"] - t0)
                        if (j + 1) & 3 == 0:
                            got.setdefault("...of them the image's (one in four)", []).append(h["cycles"] - t0)
    print("==== %s, %d steps: clocks a step, mean / 95th / worst" % (card, len(got["every step"])))
    for c, v in sorted(got.items(), key=lambda q: -len(q[1])):
        v.sort()
        print("  %-42s %6d %6d %6d   (%d)" % (c, sum(v) / len(v), v[len(v) * 95 // 100], v[-1], len(v)))
    return True


def late(card, images=1536):
    """A game replayed an image at a time through the frame itself (tgo 3), nothing stopped inside a batch: its late frames, at half refresh and at every one."""
    o = otrace()
    keys = []
    for seed in range(1, 40):                      # (one that lasts so long)
        S = sim_(card, seed)
        P, keys = o.ochecks.Auto(S, seed, .15, True), []
        while len(keys) < images and S.state != OSIM.ST_OVER:
            keys.append([P.keys() for _ in range(4)][-1])
            for _ in range(4):
                S.step(keys[-1])
        if len(keys) == images:
            break
    out = []
    with boot(card) as ui:
        g = Game(ui, card)
        g.start()
        m = g.m
        for name, key, on in (("half refresh", "Digit1", False), ("every refresh", "Digit2", True)):
            g.setting(key, T.A["FFS_RATE2"], on)
            begin(g, seed)
            m.bp_exec()
            if "ffow_z0" in g.e:                   # (what a new game's hook does: ffo3.py)
                m.write(g.eat("ffow_z0"), bytes(g.e["ffow_z1"] - g.e["ffow_z0"]))
                m.write(g.eat("ffow_m"), b"\xff"); m.write(g.eat("ffow_then"), b"\xff")
            m.write(g.eat("ffe_in"), b"\0")
            a = None
            for i in range(0, images, 192):
                chunk = keys[i:i + 192]
                m.pause()
                m.write(g.eat("ffe_tin"), bytes(chunk)); m.write(g.eat("ffe_tn"), struct.pack("<H", len(chunk))); m.write(g.eat("ffe_ti"), b"\0\0"); m.write(g.eat("ffe_tgo"), b"\3")
                a = a or g.state()
                m.run()
                while m.read(g.eat("ffe_tgo"), 1)[0] != 4:
                    m.advance(frames=4)
            m.pause()
            b = g.state()
            out.append("%s %d of %d" % (name, b["miss"] - a["miss"], b["frames"] - a["frames"]))
            m.run()
    print("==== %s: the replay from seed %d, late frames: %s" % (card, seed, "; ".join(out)))
    return True


def sim_(card, seed):
    S = ffsurf.sim(card)
    S.reset(seed)
    return S


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["vga", "cga", "herc"])
    ap.add_argument("--steps", type=int, default=0)
    ap.add_argument("--cost", action="store_true")
    ap.add_argument("--late", action="store_true")
    ap.add_argument("--break", dest="broken", metavar="FIELD")
    a = ap.parse_args()
    build()
    ok = True
    for c in a.cards:
        ok &= late(c) if a.late else cost(c, a.steps) if a.cost else trace(c, a.steps, a.broken)
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
