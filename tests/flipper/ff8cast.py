#!/usr/bin/env python3
"""WHAT STANDS IN ONE PLACE AND CHANGES ITS PICTURE, its poses in RAM (FLIPPER-SPEC 121): the VGA's cast, on the test table
ff8castt.py makes of EIGHT WAYS' own - his face in fifteen, the pelican, the boy, the clam, the moray, and four flippers that are won
and lost by the same writer.

    python3 tests/flipper/ff8cast.py [--images N] [--every]      # played: the keys worked, the view sent about, the ball put
                                                                # everywhere and held on a face, poses asked for at random, some
                                                                # before the last was whole. EVERY finished frame is the plate, each
                                                                # PIECE of the cast whole in the picture it had or the one it
                                                                # has, the flippers and the ball; and each pose asked for comes
    python3 tests/flipper/ff8cast.py --cost                      # what a piece costs, against what the tool said of it
    python3 tests/flipper/ff8cast.py --help-pages [--short]      # the pages open over it and shut; --short: so little memory that
                                                                # they take the cast's claim, and it is read again
    ... --break beam | under | want | read                      # one thing wrong on purpose: a piece written whatever the beam is
                                                                # at; what the ball keeps not taken anew; a piece said to be
                                                                # written and not (these three: RED). read, with --help-pages
                                                                # --short: the cast cannot be read again as help shuts, and the
                                                                # table plays on without it until a second help (green)

FF_NOBUILD=1: build/fftest/eightc-t720.img is there already.
"""
import argparse
import os
import random
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
import ff8                 # noqa: E402  (its boot, its keys, its picture)
import ff8castt as K       # noqa: E402
import ff8table as T8      # noqa: E402
import ffe1                # noqa: E402


M, ffs1 = ff8.M, ff8.ffs1
C = K.C                                            # (tools/ffcast.py)
T = ffe1.T = ff8.T = K.describe()
A = T.A
IMG = ff8.IMG = ffs1.B / "eightc-t720.img"
LATE = range(T8.NFL - T8.TURNS, T8.NFL)


class Game(ffe1.Game):
    TABLE = "ff8cast"


class Picture(ff8.Picture):
    """The table with each piece of the cast in the picture `shown` says, the flippers in their poses, the ball."""

    def __init__(self):
        super().__init__("vga")
        np = self.np
        self.plate = self.art.copy()
        blocks = K.cast()
        self.read = C.Reader(blocks, (0, K._P["at"]))
        self.pieces, self.owner = [], []            # a piece: (its addresses, [its pictures, addresses x 4])
        for i, (k, ids) in enumerate(self.read.box):
            for j in range(len(ids[0])):
                pics, ads = [], None
                for q in range(max(v[j] for v in ids) + 1):
                    g = np.zeros((640 * 80, 4), np.uint8)
                    ads = sorted(self.read.write(k + j, q, g))
                    pics.append(g[ads])
                self.pieces.append((np.array(ads), pics))
                self.owner.append(i)
        self.fin = {b: i for b, i in zip(range(len(K.boxes()) - T8.TURNS, len(K.boxes())), LATE)}
        self.half = 0

    def table(self, st, shown):
        a = self.plate.copy()
        v = a.reshape(-1, 4)
        for (ads, pics), q, o in zip(self.pieces, shown, self.owner):   # (a flipper as it rests, the hand that never moves with it...
            if o in self.fin:
                v[ads] = pics[q]
        for i, (spr, p) in enumerate(zip(self.fins(), st["pose"])):
            if i in LATE and p == 0:                # ...or not there: its box in the store is the one with it)
                continue
            x, y, boxes = spr
            b = boxes[p]
            a[y:y + b.shape[0], x:x + b.shape[1]] = b
        for (ads, pics), q, o in zip(self.pieces, shown, self.owner):
            if o not in self.fin:
                v[ads] = pics[q]
        return a

    def fins(self):
        if not hasattr(self, "all"):
            self.all, self.flips = self.flips, []
        return self.all

    def off(self, obs, st, shown):
        """-> where the glass is not that state (view x 320), the displays apart"""
        self.art = self.table(st, shown)
        o, e = self.undisplay(obs.copy(), self.expect(st), st["cam"])
        np = self.np
        if not hasattr(self, "pal"):
            self.wrong(o, e)
        o = o[:200]
        return (np.stack([o >> 18 & 63, o >> 10 & 63, o >> 2 & 63], -1) != self.pal[e]).any(-1)

    def judged(self, obs, st, was, now):
        """The wrong pixels, each piece that changed taken as it was or as it is: whole in one of the two."""
        shown = list(was)
        bad = self.off(obs, st, shown)
        top = st["cam"]
        for p in [p for p in range(len(was)) if was[p] != now[p]]:
            ads = self.pieces[p][0]
            ads = ads[(ads // 80 >= top) & (ads // 80 < top + 200)] - top * 80
            if not len(ads) or not bad.reshape(-1, 4)[ads].any():
                continue
            shown[p] = now[p]
            new = self.off(obs, st, shown)
            if new.sum() < bad.sum():
                bad = new
            else:
                shown[p] = was[p]
        return bad


def spoiled(g, how):
    m = g.m
    if how == "beam":                              # cst_scan: no box is ever said to be on the glass, so the beam is not minded
        a = g.vat("cst_scan")
        c = m.read(a, 0x100)
        m.write(a + c.index(b"\xA2" + struct.pack("<H", g.v["cst_lit"])), b"\x90\x90\x90")
    if how == "under":                             # cst_care: the ball's box is on no list, so what is under it goes to the glass alone
        a = g.vat("cst_care")
        c = m.read(a, 0x140)
        old = struct.pack("<H", g.v["ffv_sold"])
        at = c.index(b"\xA1" + old)
        assert c[at + 7] == 0xE8                   # (MOV AX, MOV DX, CALL .put)
        m.write(a + at + 7, b"\x90\x90\x90")
    if how == "want":                              # ffv_cst_go's piece is said to be written and is not
        a = g.vat("cst_write")
        m.write(a, b"\xE8" + struct.pack("<h", g.v["cst_pic"] - g.v["cst_write"] - 3) + b"\xC3")


def played(images, every, how):
    pic, rnd = Picture(), random.Random(5)
    np_, nb = len(pic.pieces), len(K.boxes()) - T8.TURNS
    poses = [len(b.poses) for b in K.boxes()]
    with ffs1.boot("vga", img=IMG) as ui:
        g = Game(ui, "vga")
        print("==== vga%s\n  load: %.1f s from Enter to the first frame: %.1f in reads, %.1f unpacking, %d reads" % ((", the ball at every refresh" if every else "",) + g.start()))
        m = g.m
        assert m.read(g.vat("cst_on"), 1)[0] == 1, "the module has no cast"
        m.pause()
        v = m.read(g.eat("ffe_set"), 1)[0]
        m.write(g.eat("ffe_set"), bytes([v | A["FFS_RATE2"] if every else v & ~A["FFS_RATE2"]]))
        spoiled(g, how)
        careful = g.vat("..@ffv_t_care0")
        m.bp_exec(g.eat("..@ffe_t_end"), careful)

        def image():                               # (to its end; the pieces written with care on the way are counted)
            nonlocal care
            m.run()
            while True:
                assert m.wait_stop(60) == "breakpoint"
                q = m.regs()
                if q["cs"] * 16 + q["ip"] != careful:
                    return
                care += 1
                m.run()
        care = care0 = 0
        late_ = 85000 if every else 170000         # clocks: over the refreshes an image has
        image()
        shown = lambda: list(m.read(g.vat("cst_shown"), np_))                   # noqa: E731
        keys, down = ff8.SIM.script(images * 5 + 300, 9), 0
        want, asked, waits, wrote = [0] * nb, {}, [], 0
        prev = older = was = before = None
        bad = worst = seen = held = behind = since = mixed = 0
        miss0 = g.state()["miss"]
        hold = None
        for i in range(images + 60):
            quiet = i >= images                    # (the end: nothing more is asked, and all of it comes)
            k = keys[i * 5]
            for bit, name in ((1, "ShiftLeft"), (2, "ShiftRight"), (4, "Space")):
                if (k ^ down) & bit:
                    m.key(name, down=bool(k & bit), up=not k & bit)
            down = k
            if not quiet and rnd.random() < .22:   # one, two or three of them asked for another, some mid-way
                for b in rnd.sample(range(nb), rnd.choice((1, 1, 2, 3))):
                    q = rnd.randrange(poses[b])
                    if q != want[b]:
                        want[b], asked[b] = q, i
                        m.write(g.eat("f8_want") + b, bytes([q]))
            if i % 180 == 60 and not quiet:        # THE BALL HELD ON ONE OF THEM for a second and a half, still, and that one changes under it
                b = rnd.randrange(nb)
                ads = np_ and pic.np.concatenate([pic.pieces[p][0] for p in range(np_) if pic.owner[p] == b])
                a = int(ads[len(ads) // 2])
                hold = i + 45, min(296, max(20, a % 80 * 4 + rnd.randrange(4))), a // 80, b
                want[b], asked[b] = (want[b] + 1) % poses[b], i
                m.write(g.eat("f8_want") + b, bytes([want[b]]))
            if hold and i < hold[0]:
                m.write(g.eat("ffs_x"), struct.pack("<iihh", hold[1] * 256, hold[2] * 307, 0, 0))
                m.write(g.eat("f8_left"), struct.pack("<H", 100))
                held += 1
            else:
                hold = None
                ff8.glide(g, i)
            care0, care1 = care, care0 if every else care    # (at every refresh the last whole one can be the image before's)
            image()
            obs, now, is_, at = pic.observed(m), g.state(), shown(), m.status()["cycles"]
            if prev is not None:
                wrote += sum(a != b for a, b in zip(was, is_))
                for b in [b for b in asked if [is_[p] for p in range(np_) if pic.owner[p] == b] == pic.read.box[b][1][want[b]]]:
                    waits.append((i - asked.pop(b), b))
                if abs(now["cam"] - prev["cam"]) <= 60 and prev["frames"] > 2:   # (a view that is CUT: ff8.py says why it is not judged)
                    tries = [(prev, was, is_)] + ([(older, before, was)] if older else []) + [(now, was, is_)]
                    w = None
                    for st, a, b in tries:         # (the image before's glass, or this one's: a late one is there before its own stop)
                        off = pic.judged(obs, st, a, b)
                        if w is None or off.sum() < w[0]:
                            w = int(off.sum()), off
                        if not w[0]:
                            break
                    seen += 1
                    # (A LATE IMAGE is shown a refresh before its boxes are written: the glass is the new view, with what is
                    # still to be written as it was - ff8.py)
                    for st in ([prev, now] if at - since > late_ else [prev]) if w[0] else []:
                        off, late, mix = w[1].copy() if st is prev else pic.judged(obs, now, was, is_), st is now, False
                        if late:
                            for x, y, dx, dy in ([(f["x"] * 4, f["y"], f["w"] * 4, f["h"]) for f in T.sprites("vga")]
                                                 + [(v["bx"] - 14, v["by"] - 14, 28, 28) for v in (prev, now)]):
                                y -= now["cam"]
                                off[max(0, y):max(0, y + dy), max(0, x):x + dx] = False
                        if off.any() and care > care1:   # WRITTEN UNDER THE BALL in this image, before its flip: round the ball, in its box, the
                            y, x = st["by"] - st["cam"], st["bx"]        # glass has the old picture yet - either's pixel, nothing else, and not
                            box = pic.np.zeros(off.shape, bool)          # the next time
                            box[max(0, y - 15):max(0, y + 15), max(0, x - 18):x + 18] = True
                            old = was if care > care0 else before        # (at every refresh it may have been the image before that wrote it)
                            off &= ~(box & (~pic.off(obs, st, old) | ~pic.off(obs, st, is_)))
                            mix = True
                        if not off.any():
                            w, behind, mixed = (0, None), behind + late, mixed + mix
                            break
                    if w[0]:
                        bad, worst = bad + 1, max(worst, w[0])
                        if bad <= 12:
                            ys, xs = pic.np.nonzero(w[1])
                            M.write_png_rgb(str(ffe1.OUT / ("cast-wrong%d.png" % bad)), *m.fbuf())
                            print("     wrong image %d (%d with care, %dk clocks): %d pixels in x %d to %d, line %d to %d; view %d, ball %d,%d, poses %s, on %s" % (
                                i, care - care0, (at - since) // 1000, w[0], xs.min(), xs.max(), ys.min() + prev["cam"], ys.max() + prev["cam"], prev["cam"], prev["bx"], prev["by"], prev["pose"][:8], want))
                            for p, (ads, pics) in enumerate(pic.pieces):      # (what the card's memory has of each piece: some picture whole, or none)
                                got = [bytearray(q) for q in m.planes(0, 51200)] if p == 0 else got
                                have = pic.np.array([[got[k][a] for k in range(4)] for a in ads], pic.np.uint8)
                                n = [int((have != q).sum()) for q in pics]
                                if n[is_[p]] and K.boxes()[pic.owner[p]].sprite is None:
                                    print("       piece %d of %s, lines %d to %d: says %d, wants %d, and is off by %s" % (
                                        p, K.boxes()[pic.owner[p]].name, ads[0] // 80, ads[-1] // 80, is_[p], pic.read.box[pic.owner[p]][1][(want + [0] * 9)[pic.owner[p]]][p - pic.read.box[pic.owner[p]][0]], n))
            older, before, prev, was, since = prev, was, now, is_, at
        miss = prev["miss"] - miss0
        left = sum(m.read(g.vat("cst_cnt"), len(K.boxes())))
        m.bp_exec()
        end = [b for b in range(nb) if [is_[p] for p in range(np_) if pic.owner[p] == b] != pic.read.box[b][1][want[b]]]
    waits.sort()
    print("  %d late images caught before their boxes were written, %d with the old picture yet round a ball that was written under" % (behind, mixed))
    print("  %d images judged: %d wrong (worst %d pixels), %d late; %d pieces written, %d of them with care; %d images with the ball held on a box that changed" % (seen, bad, worst, miss, wrote, care, held))
    print("  %d poses came whole: %d images after they were asked for in the middle, %d for nineteen in twenty, %d at most; the end: %s" % (
        len(waits), waits[len(waits) // 2][0], waits[len(waits) * 19 // 20][0], waits[-1][0], "each is as asked" if not end and not left else "NOT %s (%d)" % (end, left)))
    assert behind * 50 <= seen, "too many of those"
    assert images < 600 or care > 10, "nothing was written under a ball: this says nothing of it"
    assert images < 1000 or len(waits) > 100, "too few changes for this to say anything"
    return not bad and not end


def helped(short, how):
    """The help pages opened and shut over a cast half changed. short: with every hole of the heap held by a claim that is pinned,
    so that help has to borrow the cast's: its bytes are then help's, and the cast's again as it shuts. how = "read": that read
    is made to fail, and nothing may be written out of what is there; a second help gives it back."""
    pic, H = Picture(), __import__("heapmap")
    MAX, SZ = H.MEM_MAX, H.MC_SIZE
    with ffs1.boot("vga", img=IMG) as ui:
        g = Game(ui, "vga")
        g.start()
        m = g.m
        m.pause()
        seg = struct.unpack("<H", m.read(g.vat("cst_seg"), 2))[0]
        size = len(K.cast()[0])
        block = lambda: m.read(seg << 4, size)                                  # noqa: E731
        first = block()
        end, np_, nb = g.eat("..@ffe_t_end"), len(pic.pieces), len(K.boxes())
        lent, on = lambda: m.read(g.at("ff_lent"), 1)[0], lambda: m.read(g.vat("cst_on"), 1)[0]     # noqa: E731
        if short:
            word = lambda n: struct.unpack("<H", m.read(m.sym(n), 2))[0]        # noqa: E731
            raw = m.read(m.sym("mem_tab"), MAX * SZ)
            cl = sorted((c for c in (H.Claim(raw[k * SZ:(k + 1) * SZ]) for k in range(MAX)) if c.seg), key=lambda c: c.seg)
            free = [k for k in range(MAX) if raw[k * SZ:k * SZ + 2] == b"\0\0"]
            at, n = word("mem_base"), 0
            for k in range(MAX):                   # (the kernel's caches, which a claim would have: they are not to be had)
                c = H.Claim(raw[k * SZ:(k + 1) * SZ])
                if c.seg and c.purgeable:
                    m.write(m.sym("mem_tab") + k * SZ + 4, struct.pack("<H", 0xFF13))
                    n += c.para
            for s_, e in [(c.seg, c.end) for c in cl] + [(word("mem_top"), 0)]:
                if s_ - at >= 256:
                    m.write(m.sym("mem_tab") + free.pop() * SZ, struct.pack("<5H", at, s_ - at, 0xFF13, 0, 0))
                    n += s_ - at
                at = max(at, e)
            print("  %d KB of holes and caches held" % (n // 64))
        pose = [len(b.poses) for b in K.boxes()]
        ok, turn = True, 0

        def play(n, change):
            """n images; -> what of the glass is wrong at the last (the pieces as the module says they are)"""
            nonlocal turn
            m.bp_exec(end)
            for i in range(n):
                if change and i % 9 == 0:
                    turn += 1
                    m.write(g.eat("f8_want"), bytes([turn * 3 % pose[b] if b < 5 else 0 for b in range(nb)]))
                m.write(g.eat("ffs_x"), struct.pack("<iihh", 74 * 256, 230 * 307, 0, 0))      # (the ball held where three of them are in the view)
                m.write(g.eat("f8_left"), struct.pack("<H", 100))
                before = g.state(), list(m.read(g.vat("cst_shown"), np_))
                m.run()
                assert m.wait_stop(60) == "breakpoint"
            m.bp_exec()                            # (the glass is the image before's, as in played)
            return min(int(pic.judged(pic.observed(m), st, before[1], list(m.read(g.vat("cst_shown"), np_))).sum()) for st in (before[0], g.state()))

        def help_():
            m.bp_exec(g.at("..@ff_t_hwait"))
            m.key("KeyH", down=True, up=False)
            m.run()
            assert m.wait_stop(60) == "breakpoint", "help did not open"
            m.bp_exec()
            m.run()
            m.key("KeyH", down=False, up=True)
            M.guest_sleep(m, .5)
            m.key("ArrowRight")
            M.guest_sleep(m, 1.5)
            m.pause()
            got = lent(), on(), block() == first
            if how == "read":                      # ff_castrd: the disk is said not to be ours
                a = g.at("ff_castrd")
                c = m.read(a, 40)
                m.write(a, b"\xC3")
            t = m.status()["cycles"]
            m.bp_exec(g.at("..@ff_t_frame"))
            m.key("KeyH", down=True, up=False)
            m.run()
            assert m.wait_stop(60) == "breakpoint", "help did not shut"
            t = (m.status()["cycles"] - t) / M.GUEST_HZ
            m.bp_exec()
            m.key("KeyH", down=False, up=True)
            if how == "read":
                m.write(a, c[:1])
            return got, t

        def said(what, good):
            nonlocal ok
            print("  %s%s" % (what, "" if good else "   WRONG"))
            ok = ok and good
        bad = play(5, True)
        said("%d of its pieces to come as help opens" % sum(m.read(g.vat("cst_cnt"), nb)), sum(m.read(g.vat("cst_cnt"), nb)) > 0)
        (l, o, same), t = help_()
        said("help open: its claim %s, the module %s, its bytes %s" % ("lent" if l else "its own", "has it" if o else "has none", "as they were" if same else "help's"),
             (l, o, same) == ((1, 0, False) if short else (0, 1, True)))
        if how == "read":
            said("shut, and not read again: the module has none (%d), and is asked for more" % on(), lent() == 1 and on() == 0)
            bad = play(30, True)
            said("%d pixels wrong 30 images on" % bad, not bad)
            how = None
            (l, o, same), t = help_()
        said("shut in %.1f s: given back (%d), the module has it (%d), every byte as it was" % (t, lent(), on()), not lent() and on() == 1 and block() == first)
        bad = play(40, True)
        bad += play(120, False)
        left = sum(m.read(g.vat("cst_cnt"), nb))
        is_ = list(m.read(g.vat("cst_shown"), np_))
        went = sum(is_[p] != 0 for p in range(np_))
        said("160 images on: %d pixels wrong, %d pieces to come, %d not as the plate has them" % (bad, left, went), not bad and not left and went > 5)
    return ok


def cost():
    """The tower's own clocks for every picture of every piece, on the running table, against the tool's price."""
    pic = Picture()
    with ffs1.boot("vga", img=IMG) as ui:
        g = Game(ui, "vga")
        g.start()
        m = g.m
        a, b, c0, c1 = (g.vat("..@ffv_t_" + n) for n in ("cst0", "cst1", "care0", "care1"))
        rnd, got, care = random.Random(2), [], []
        t = 0
        m.pause()
        m.bp_exec(a, b, c0, c1)
        want = [0] * 5
        while len(got) < 700:
            m.run()
            if m.wait_stop(3) != "breakpoint":
                m.pause()
                for x in range(5):
                    want[x] = rnd.randrange(len(K.boxes()[x].poses))
                m.write(g.eat("f8_want"), bytes(want))
                continue
            q, at = m.regs(), m.status()["cycles"]
            ip = q["cs"] * 16 + q["ip"]
            if ip in (a, c0):
                t, bx = at, q["bx"]
            elif ip == b:
                got.append((at - t, bx, m.read(g.vat("cst_shown") + bx, 1)[0]))
            else:
                care.append((at - t, bx))
            if rnd.random() < .05:
                x = rnd.randrange(5)
                want[x] = rnd.randrange(len(K.boxes()[x].poses))
                m.write(g.eat("f8_want"), bytes(want))
        m.bp_exec()
    over, worse, rel, tot, ads = 0, 0, [], 0, 0
    for t, p, q in got:
        said = C.price(pic.read, p, q)
        over += t > 4 * pic.read.piece[p]["COST"]
        worse += t > 4 * pic.read.piece[p]["COST"] + 4000    # (a timer's tick inside it: some 3k)
        rel.append(t / said)
        tot, ads = tot + t, ads + len(pic.pieces[p][0])
    rel.sort()
    print("  %d pieces written: %.1f clocks an address; the tool's price x %.2f in the mean, %.2f to %.2f; over what the block says: %d" % (
        len(got), tot / ads, sum(rel) / len(rel), rel[0], rel[-1], over))
    if care:
        print("  %d with care: %.2f times their price in the mean, %.2f at most" % (len(care), sum(t / (4 * pic.read.piece[p]["COST"]) for t, p in care) / len(care),
                                                                              max(t / (4 * pic.read.piece[p]["COST"]) for t, p in care)))
    return over * 12 <= len(got) and not worse


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["vga"])
    ap.add_argument("--images", type=int, default=1500)
    ap.add_argument("--every", action="store_true")
    ap.add_argument("--cost", action="store_true")
    ap.add_argument("--help-pages", action="store_true")
    ap.add_argument("--short", action="store_true", help="...with no memory for them but the cast's")
    ap.add_argument("--break", dest="how", choices=("beam", "under", "want", "read"))
    a = ap.parse_args()
    if not os.environ.get("FF_NOBUILD"):
        subprocess.run(["make", "BUILD=%s" % ffs1.B.relative_to(ROOT), "FFTEST=1", str(IMG.relative_to(ROOT))], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    ffe1.B = ffs1.B
    ffe1.OUT.mkdir(parents=True, exist_ok=True)
    ok = cost() if a.cost else helped(a.short, a.how) if a.help_pages else played(a.images, a.every, a.how)
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
