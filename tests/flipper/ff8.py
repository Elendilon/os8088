#!/usr/bin/env python3
"""EIGHT FLIPPERS OF A TABLE'S OWN KIND (FLIPPER-SPEC 119): apps/flipper/fffin.inc's strokes and strikes against
EIGHT WAYS' model, step for step, and what the VGA's module has for them against the picture. The table is a test's
(ff8fins.asm, ff8table.py): on no disk that ships.

    python3 tests/flipper/ff8.py [vga|cga|herc] [--steps N]     # every value of every step is ff8sim.py's, whose
                                                                # flippers are osim.py's own two routines
    python3 tests/flipper/ff8.py [card] --cost                  # what the two cost, clocks
    python3 tests/flipper/ff8.py vga --picture [--images N]     # played: every finished frame is the plate, the flippers in
                                                                # their poses and the ball, wherever the view is
    ... --break trace | shape | turn                            # one thing wrong on purpose, to see it fail: a flipper's front
                                                                # turned round; a band of the clean copy moved; the
                                                                # runs of the pair that is coming not written

FF_NOBUILD=1: build/fftest/eight-t720.img is there already.
"""
import argparse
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
import ffe1                # noqa: E402
import ffs1                # noqa: E402  (its machines: a 720KB drive for B:)
import ff8table            # noqa: E402

T = ffe1.T = ff8table.describe()
SIM, TAB = ff8table.model()
IMG = ffs1.B / "eight-t720.img"


def build():
    if not os.environ.get("FF_NOBUILD"):
        subprocess.run(["make", "BUILD=%s" % ffs1.B.relative_to(ROOT), "FFTEST=1", str(IMG.relative_to(ROOT))], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    ffe1.B = ffs1.B
    ffe1.OUT.mkdir(parents=True, exist_ok=True)


class Game(ffe1.Game):
    TABLE = "ff8fins"


def reader(g):
    """-> (a logged step's bytes, read(bytes, offset) -> (the snapshot as Sim.snap has it, the step count's low word, the events))"""
    at, size = {}, 0
    lst = struct.unpack("<20H", g.m.read(g.eat("f8_tlist"), 40))
    for a, n in zip(lst[::2], lst[1::2]):
        if not n:
            break
        at[a], size = size, size + n
    o = lambda n: at[g.e[n]]                                                     # noqa: E731
    U = struct.unpack_from

    def read(b, p):
        band, held, down, _ = b[p + o("fin_band"):p + o("fin_band") + 4]
        nev = U("<H", b, p + o("ffs_nev"))[0] // 2
        return (list(U("<iihh", b, p + o("ffs_x"))) + list(U("<8H", b, p + o("ffs_fp"))) + list(U("<8h", b, p + o("fin_side"))) + [band, held, down, b[p + o("fin_on")]]
                + list(U("<3H", b, p + o("f8_left"))), U("<H", b, p + o("ffs_t"))[0], list(U("<%dH" % nev, b, p + o("ffs_nev") + 2)))
    return size, read


def begin(g):
    m = g.m
    m.pause()
    m.write(g.eat("ffe_tn"), b"\0\0")
    m.write(g.eat("ffe_tgo"), b"\2")
    m.bp_exec()                                    # (off the stop it stands on, first)
    m.advance(cycles=60)
    m.bp_exec(g.eat("..@ffe_t_tbatch"))
    m.run()
    assert m.wait_stop(60) == "breakpoint", "the reset never ended"


def batches(g, keys, size):
    """The inputs through the guest, a batch at a time: yields (the first step's number, how many)."""
    m, room = g.m, (g.e["ffe_tab"] - g.e["ffe_tlog"] - 15) // size
    for i in range(0, len(keys), room):
        chunk = keys[i:i + room]
        m.pause()
        m.write(g.eat("ffe_tin"), bytes(chunk))
        m.write(g.eat("ffe_tn"), struct.pack("<H", len(chunk)))
        m.write(g.eat("ffe_tgo"), b"\1")
        yield i, len(chunk)


def trace(card, steps, broken):
    rate = T.RATES[card]
    keys, want, met = SIM.record(rate, steps)
    print("==== %s, %d steps a second: the script has met %s" % (card, rate, ", ".join("%s %d" % v for v in sorted(met.items()))))
    names = [f["name"] for f in TAB["flippers"]]
    need = [n + " struck" for n in names] + [n + " struck down" for n in names[:2]] + [n + " let by, or behind it" for n in names[2:]]
    assert steps < 20000 or all(met.get(n) for n in need), "the script never met: %s" % [n for n in need if not met.get(n)]
    with ffs1.boot(card, img=IMG) as ui:
        g = Game(ui, card)
        g.start()
        m = g.m
        size, read = reader(g)
        begin(g)
        if broken:                                 # (the arm's front turned round: a ball is let by from above)
            a = g.eat("ffo") + T.A["FFO_FIN"] + 2 * T.A["FFIN_SIZE"] + T.A["FFIN_FRONT"]
            m.write(a, struct.pack("<h", -struct.unpack("<h", m.read(a, 2))[0]))
        for i, n in batches(g, keys, size):
            m.bp_exec()
            m.advance(cycles=60)
            m.bp_exec(g.eat("..@ffe_t_tbatch"))
            m.run()
            assert m.wait_stop(120) == "breakpoint", "the batch never ended"
            log = m.read(g.eat("ffe_tlog"), n * size)
            for j in range(n):
                snap, t, ev = read(log, j * size)
                ws, we = want[i + j]
                bad = [(f, a, b) for f, a, b in zip(SIM.FIELDS, ws, snap) if a != b]
                bad += [("t", i + j + 1 & 0xFFFF, t)] if t != i + j + 1 & 0xFFFF else []
                bad += [("events", we, ev)] if ev != we else []
                if bad:
                    print("  MISMATCH at step %d (input %02x): %s" % (i + j, keys[i + j], ", ".join("%s model %s guest %s" % f for f in bad)))
                    if i + j:
                        print("     the step before: %s" % dict(zip(SIM.FIELDS, want[i + j - 1][0])))
                    return False
    print("     %d steps, every one of %d values and the step's events: all matched" % (steps, len(SIM.FIELDS)))
    return True


def cost(card, steps):
    keys = SIM.script(steps)
    with ffs1.boot(card, img=IMG) as ui:
        g = Game(ui, card)
        g.start()
        m = g.m
        size, _ = reader(g)
        begin(g)
        marks = {g.eat(n): n[-1] for n in ("..@f8_t_0", "..@f8_t_1", "..@f8_t_2", "..@f8_t_3", "..@f8_t_4")}
        marks[g.eat("..@fin_t_hit")] = "h"
        move, ball, hit = [], [], []
        for i, n in batches(g, keys, size):
            with M.bp_trace(m, *marks, log=True, cap=200000) as tr:
                m.run()
                while m.read(g.eat("ffe_tgo"), 1)[0] != 4:
                    m.advance(frames=1)
            last, struck = {}, False
            for h in tr.hits:
                k = marks.get(h["addr"])
                struck = struck and k != "2" or k == "h"
                if k == "1" and "0" in last:
                    move.append(h["cycles"] - last["0"])
                if k == "3" and "2" in last:
                    (hit if struck else ball).append(h["cycles"] - last["2"])
                last[k] = h["cycles"]
        q = lambda v: "%6d %6d %6d   (%d)" % (sum(v) / len(v), sorted(v)[len(v) * 95 // 100], max(v), len(v))         # noqa: E731
        print("==== %s, clocks a step: mean, 95th, worst (steps)" % card)
        print("  the step's head and fin_move        %s" % q(move))
        print("  fin_ball, nothing touched           %s" % q(ball))
        print("  fin_ball with a flipper touched     %s" % q(hit))
        still = sorted(move)[:len(move) // 10]
        print("  ...the head with none moving        %s" % q(still))
    return True


class Picture(ffe1.Picture):
    def wrong(self, obs, exp, fine=False):
        """Every colour: this table has no cycle, and each entry is one colour of its palette, as the card's 6 bits have it."""
        np = self.np
        if not hasattr(self, "pal"):
            p = np.frombuffer(T.art("vga")[1], np.uint8).reshape(256, 3).astype(np.int32)
            b = np.frombuffer(T.ball_palette(), np.uint8).reshape(-1, 3)
            p[64:64 + len(b)] = b
            self.pal = p
            self.black = int(p[0][0]) << 18 | int(p[0][1]) << 10 | int(p[0][2]) << 2
        o = obs[:exp.shape[0]]
        off = (np.stack([o >> 18 & 63, o >> 10 & 63, o >> 2 & 63], -1) != self.pal[exp]).any(-1)
        ys, xs = np.nonzero(off)
        self.where = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None
        return len(xs)


GLIDE, SPEEDS = 80, (8, 14, 24)                     # every so many images the ball is sent the length of the table, so many lines an image


def glide(g, i):
    """THE VIEW GOES THE WHOLE WAY, as a hard flip sends it and as a slow ball does: the ball's line written in every image, one way and
    the next time the other, along a column with nothing in it. -> is it one of those images"""
    n, k = divmod(i, GLIDE)
    v = SPEEDS[n // 2 % len(SPEEDS)]
    if not n or k * v > 540:
        return False
    y = 30 + k * v if n & 1 else 570 - k * v
    g.m.write(g.eat("ffs_x"), struct.pack("<iihh", 74 * 256, y * 307, 0, (v if n & 1 else -v) * 307 // 4))
    g.m.write(g.eat("f8_left"), struct.pack("<H", 100))
    return True


def picture(card, images, broken):
    """The game played by a script's keys, down on the machine's own; the view goes where the ball is put, and all the way in glide()."""
    assert card == "vga", "this table has a picture for the VGA alone"
    pic, bad, seen = Picture(card), 0, 0
    with ffs1.boot(card, img=IMG) as ui:
        g = Game(ui, card)
        print("==== %s\n  load: %.1f s from Enter to the first frame: %.1f in reads, %.1f unpacking, %d reads" % ((card,) + g.start()))
        m = g.m
        if broken == "turn":                       # (turn_image counts its runs and writes none: `call far` out of it)
            a = g.eat("turn_put")
            code = m.read(a, 160)
            at = code.index(b"\xFF\x1E")
            m.write(a + at, b"\x90" * 4)
        if broken == "shape":                      # (each clean copy's bands from an address on: what is under a flipper that changes
            for i in range(ff8table.NFL):          # with the ball over it, and what goes down when the glass holds no one pose)
                rec = g.vat("ffv_fj") + T.A["FFJ_FLIP"] + i * T.A["FFJF_SIZE"]
                for k in range(ff8table.MOST):
                    at = g.vat("ffv_fj") + g.word(rec + T.A["FFJF_ROWS"]) + 2 * T.NPOSE + T.A["FFBD_B"] + k * T.A["FFBB_SIZE"] + T.A["FFBB_AT"]
                    m.write(at, struct.pack("<H", g.word(at) + 1))
        keys, down, met = SIM.script(images * 5, 9), 0, {}
        m.pause()
        m.bp_exec(g.eat("..@ffe_t_end"))
        m.run()
        assert m.wait_stop(60) == "breakpoint"
        prev, older, miss0, worst, runs, cuts, cams, late, steps, behind, was = None, None, g.state()["miss"], 0, 0, 0, set(), [0, 0], 0, 0, 0
        for i in range(images):
            k = keys[i * 5]
            for bit, name in ((1, "ShiftLeft"), (2, "ShiftRight"), (4, "Space")):
                if (k ^ down) & bit:
                    m.key(name, down=bool(k & bit), up=not k & bit)
            down = k
            sent = glide(g, i)
            before = g.word(g.eat("turn_left"))
            m.run()
            assert m.wait_stop(60) == "breakpoint"
            obs, now, at = pic.observed(m), g.state(), m.status()["cycles"]
            cuts += prev is not None and abs(now["cam"] - prev["cam"]) > 60
            if prev is not None and abs(now["cam"] - prev["cam"]) <= 60:       # (THE VIEW IS CUT to a ball that is put elsewhere, which no table's
                # own rules do downward: the flippers there go down behind the beam, one refresh)
                def judged(st):
                    return pic.wrong(*pic.undisplay(obs.copy(), pic.expect(st), st["cam"]))
                w = judged(prev)
                if w:                              # (whole in ONE of its neighbours' states: a late image is on the glass before its own stop,
                    w, where = min([(w, pic.where)] + [(judged(v), pic.where) for v in (older, now) if v is not None], key=lambda v: v[0])       # or stands past it)
                seen += 1
                top = prev["cam"]
                cams.add(top // 40)
                for f, p in zip(ff8table.sprites("vga"), prev["pose"]):
                    if f["y"] < top + 200 and f["y"] + f["h"] > top:
                        met[f["name"], p] = met.get((f["name"], p), 0) + 1
                if w and at - was > 170000:        # (A LATE IMAGE is shown a refresh before its boxes are written: the glass is
                    o, e = pic.undisplay(obs.copy(), pic.expect(now), now["cam"])       # the new view, with what is still to be written as it was)
                    for x, y, dx, dy in ([(f["x"] * 4, f["y"], f["w"] * 4, f["h"]) for f in ff8table.sprites("vga")]
                                         + [(v["bx"] - 14, v["by"] - 14, 28, 28) for v in (prev, now)]):
                        y -= now["cam"]
                        a, b = max(0, y), max(0, y + dy)
                        o[a:b, x:x + dx], e[a:b, x:x + dx] = pic.black, 0
                    if not pic.wrong(o, e):
                        w, behind = 0, behind + 1
                if w:
                    bad, worst = bad + 1, max(worst, w)
                    if bad <= 4:
                        M.write_png_rgb(str(ffe1.OUT / ("ff8-wrong%d.png" % bad)), *m.fbuf())
                        print("     wrong image %d: %d pixels in %s; view %d, ball %d,%d, poses %s, turn %d with %d runs to come" % (
                            i, w, where, top, prev["bx"], prev["by"], prev["pose"][:8], m.read(g.eat("turn_for"), 1)[0], g.word(g.eat("turn_left"))))
            left = g.word(g.eat("turn_left"))
            runs = max(runs, left)
            if sent and prev is not None and now["miss"] != prev["miss"]:
                late[before > left] += 1
            steps += 0 < before - left <= 3
            older, prev, was = prev, now, at
        miss = prev["miss"] - miss0
        m.bp_exec()
    want = {(n, k) for n, p in ff8table.FINS for k in range(len(p) + (n[-1] in "34"))}
    print("  %d images: %d wrong (worst %d pixels), %d late; views in %d stretches of 40 lines; a turn of %d runs and more was seen begun; %d cuts of the view"
          % (seen, bad, worst, miss, len(cams), runs, cuts))
    print("  the view sent the whole way %d times: %d late images with runs written in them, %d without; %d images wrote a few runs" % (
        (images - 1) // GLIDE, late[1], late[0], steps))
    print("  %d of the %d poses were in a view; not: %s" % (len(want & set(met)), len(want), sorted(want - set(met))))
    print("  %d late images caught before their boxes were written" % behind)
    assert behind * 100 <= seen, "too many of those"
    assert images < 1500 or not want - set(met), "the run did not show every pose"
    return not bad


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["vga"])
    ap.add_argument("--steps", type=int, default=60000)
    ap.add_argument("--images", type=int, default=1500)
    ap.add_argument("--cost", action="store_true")
    ap.add_argument("--picture", action="store_true")
    ap.add_argument("--break", dest="broken", choices=("trace", "shape", "turn"))
    a = ap.parse_args()
    build()
    ok = True
    for c in a.cards:
        ok &= cost(c, min(a.steps, 3000)) if a.cost else picture(c, a.images, a.broken) if a.picture else trace(c, a.steps, a.broken)
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
