#!/usr/bin/env python3
"""Floppy Flipper: "BALL EVERY REFRESH" CHOOSES FOR ITSELF (FLIPPER-SPEC 101.3).

Suite row flipper-auto-<card> (soak). MartyPC is a 4.77 MHz 8088, where the answer is
no; the others are had by poking the test's count and the kernel's word for the CPU.
On the shipped engine:

  the test   run by the window itself: a count, and this machine's is over the line
  the box    what will happen, for a count at the line and one past it, on this card;
             for the counts of the two machines the line is drawn between (an 8088 at
             7.16 MHz: yes; a V20 at 4.77 MHz: no); for a 286, which is not timed; and
             for each of the three things a record says (nothing, yes, no) with each of
             the machine's two
  a click    the player's own yes or no; a click back is the machine's again, and
             nothing is kept; another control's click leaves the kept word alone
  the file   a record from before this (a tick, and none) reads as it did; the no and
             the yes are in FLIPPER.CFG after Esc
  the game   begins at the rate the box said, and a machine with time to spare at half
             refresh may halve every step (101.5)

    python3 tests/flipper/ffauto.py [vga|cga|herc ...]
    python3 tests/flipper/ffauto.py --machine 8088-7.16-oti037c [--disk build/640k-360.img] [--runs N] [--shots DIR] [--turbo]

--machine: A BENCH AND NO ROW (FLIPPER-SPEC 101.1's last column, 118.14): what ONE machine reads and does by
itself, from the disk that ships. MACHINE is ffrate.py's name of one (marty-vga; 8088-7.16-oti037c, v20-4.77-cga:
86Box). The window's test as the machine runs it, --runs times; the box as the options show it with nothing kept;
the picture of that page; then Play, and the rate and the half-steps of the game that begins. Exit status 1 when
the box, the line and the game do not agree.
"""
import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ffe1                # noqa: E402
import ffhs                # noqa: E402
import os88marty as M      # noqa: E402
import os88ui              # noqa: E402

A = ffe1.T.A
RATE2, FINE, HALF = A["FFS_RATE2"], A["FFS_FINE"], A["FFYO_HALF"]
ON = 10                    # os88ui.inc OS88UI_CK_ON
# WHAT THE LINE IS HELD TO (FLIPPER-SPEC 101.2, 118.14), on every card: an 8088 at 7.16 MHz is given the ball
# at every refresh by itself, a V20 at 4.77 MHz is not. The first is the most a real one reads by any of the
# three reckonings (MartyPC's 4,814 at 4.77 MHz by two thirds); the second what 86Box's reads, a real one more
IN716, OUT477 = 3210, 3808


class Window(ffhs.Run):
    """The game's window, its options and the shell part's own words"""

    def __init__(self, ui, card, stem="EVENTHZN"):
        super().__init__(ui, card, stem)
        self.sh = ffe1.syms("ffshell")

    def at(self, n):
        return self.m.lin(self.g.word(self.g.at("ff_wds")), 0) + self.sh[n]

    def sw(self, n, v=None):
        if v is None:
            return self.g.word(self.at(n))
        self.m.write(self.at(n), struct.pack("<H", v))

    def key(self, k):
        self.m.run(); self.m.key(k); M.guest_sleep(self.m, 5 if k == "Escape" else 2); self.m.pause()

    def shut(self):
        """Esc, off the options' page"""
        for n in range(3):
            self.key("Escape")
            if not self.m.read(self.at("ffw_page"), 1)[0]:
                return
            print("     (Esc %d: the page is still up)" % (n + 1))
        raise AssertionError("the options' page does not go")

    def set(self, v=None):
        a = self.g.at("ff_sh") + A["FFSB_CFG"] + A["FFY_SET"]
        if v is None:
            return self.m.read(a, 1)[0]
        self.m.write(a, bytes([v]))

    def box(self, cal, rec):
        """The options' page opened on a count and a record -> the box"""
        self.sw("ffw_cal", cal); self.set(rec)
        self.key("KeyO")
        for _ in range(10):                        # (the tables' page may still be at its picture)
            if self.m.read(self.at("ffw_page"), 1)[0]:
                break
            self.m.run(); M.guest_sleep(self.m, 1); self.m.pause()
        self.m.run(); M.guest_sleep(self.m, 0.5); self.m.pause()     # (the page's word is written before its boxes')
        return self.m.read(self.at("ffw_cball") + ON, 1)[0]


def run(card):
    img = ffhs.disk(card, "EVENTHZN")
    with os88ui.boot("build/os8088-360.img", apps=str(img), machine=ffe1.MACHINE[card], quick=True) as ui:
        w = Window(ui, card)
        g, m, say = w.g, w.m, w.say
        print("==== %s" % card)
        m.pause()
        line = g.word(w.at("ffw_fastn") + 2 * {"vga": 0, "cga": 1, "herc": 2}[card])
        w.key("KeyO"); m.run(); M.guest_sleep(m, 3); m.pause()
        cal = w.sw("ffw_cal")
        say("the window's test: %d counts, the line here %d; the box is not ticked" % (cal, line),
            line < 4000 < cal < 6000 and not m.read(w.at("ffw_cball") + ON, 1)[0], cal)
        w.shut()
        for c, on in ((line, 1), (line + 1, 0)):
            got = w.box(c, FINE)
            say("a count of %d: the box is %s" % (c, "ticked" if on else "not"), got == on,
                (got, w.sw("ffw_cal"), w.set(), m.read(w.at("ffw_page"), 1)[0], line))
            w.shut()
        # THE LINE'S OWN FIGURE (118.14): the two machines it is drawn between, by their counts
        for c, on, who in ((IN716, 1, "an 8088 at 7.16 MHz, as a real one reads at most"),
                           (OUT477, 0, "a V20 at 4.77 MHz, as 86Box's reads: the least")):
            got = w.box(c, FINE)
            say("%d counts, %s: the box is %s" % (c, who, "ticked" if on else "not"), got == on, (got, line))
            w.shut()
        # a 286 is not timed
        tier = m.sym("cpu_tier")
        was = m.read(tier, 1)
        m.write(tier, b"\1")
        got = w.box(0, FINE)
        say("a 286: ticked, and no test was run", got == 1 and w.sw("ffw_cal") == 1, (got, w.sw("ffw_cal")))
        w.shut()
        m.write(tier, was)
        # the record's three words, the machine's two; and what a click makes of each
        for auto, c in ((1, line), (0, line + 1)):
            for rec, shown in ((0, auto), (RATE2, 1), (HALF, 0)):
                got = w.box(c, rec | FINE)
                w.key("KeyM"); w.key("KeyM")       # (the music's box, twice: not ours)
                kept = w.set()
                w.key("KeyB")
                one, tick = w.set(), m.read(w.at("ffw_cball") + ON, 1)[0]
                want = 0 if (1 - shown) == auto else HALF if shown else RATE2
                w.key("KeyB")
                two = w.set()
                back = 0 if shown == auto else rec
                say("the machine says %s, the record %s: the box %s; a click keeps %d, another %d" % (
                    "yes" if auto else "no", {0: "nothing", RATE2: "yes", HALF: "no"}[rec], "ticked" if shown else "not", want, back),
                    got == shown and kept == rec | FINE and one == want | FINE and tick == 1 - shown and two == back | FINE,
                    (got, kept, one, tick, two))
                w.shut()
        # every box's key takes it off again when the page opened with it on
        for k, bit in (("KeyG", A["FFYO_BALL5"]), ("KeyK", A["FFYO_KEYS2"]), ("KeyF", FINE)):
            w.box(line, FINE | A["FFYO_BALL5"] | A["FFYO_KEYS2"])
            w.key(k)
            off = w.set()
            w.key(k)
            greyed = card == "vga" and bit == FINE
            say("%s turns its box off, and on again%s" % (k, ": greyed here, and what is kept stands" if greyed else ""),
                bool(off & bit) == greyed and w.set() & bit, (off, w.set()))
            w.shut()
        # the file
        for rec in (HALF, RATE2):
            w.box(line if rec == HALF else line + 1, FINE)
            w.key("KeyB"); w.shut()
            m.run(); M.guest_sleep(m, 6); m.pause()
            m.flush(1, str(ffhs.OUT / "auto.img"))
            c = ffhs.cfgfile(ffhs.OUT / "auto.img")
            say("FLIPPER.CFG has the player's %s" % ("no" if rec == HALF else "yes"), c[A["FFY_SET"]] == rec | FINE, c[A["FFY_SET"]])
        # the game
        hmax = {"vga": 0, "cga": 12, "herc": 13}[card]
        spare = 0x7FFF
        mid = line + 100                             # (over the line, within FFW_QUICK's 3,500: half, with time to spare)
        assert mid <= 3500, "no count is over the line and within FFW_QUICK any more"
        for c, rec, on, h in ((line, 0, 1, spare), (line, HALF, 0, spare), (mid, 0, 0, spare), (4800, 0, 0, hmax), (4800, RATE2, 1, hmax)):
            w.sw("ffw_cal", c); w.set(rec | FINE)
            w.launch()
            s, k = m.read(g.eat("ffe_set"), 1)[0], g.word(g.eat("ffe_k") + A["FFK_HMAX"])
            say("a count of %d and a record of %d: the game at %s refresh, steps up to %d halved" % (c, rec, "every" if on else "half", h),
                s & RATE2 == on and k == h and s & FINE, (s, k))
            m.run(); m.key("Escape"); M.guest_sleep(m, 9); m.pause(); g.rebase()
        print("  %s: %s" % (card, "right" if not w.bad else "WRONG, %d" % w.bad))
        return not w.bad


def reads(name, disk, runs, shots, turbo=False):
    """--machine: the count, the box and the game of one machine, by itself"""
    import ffrate
    card, mach = ffrate.machine(name)
    marty = name.startswith("marty-")
    stem = "640K" if "640k" in Path(disk).name.lower() else "EVENTHZN"
    assert marty or not turbo, "--turbo is MartyPC's own: an 86Box machine has its clock in its name"
    kw = dict(extra=("--turbo",)) if turbo else {}
    with os88ui.boot("build/os8088-360.img", apps=str(disk), machine=mach, quick=True, **kw) as ui:
        w = Window(ui, card, stem)
        g, m, say = w.g, w.m, w.say
        m.pause()
        line = g.word(w.at("ffw_fastn") + 2 * {"vga": 0, "cga": 1, "herc": 2}[card])
        quick = 3500                                    # (FFW_QUICK: no word of the part holds it)
        rec = w.set()
        print("==== %s (%s), %s; the %s's line %d; the disk's record %d" % (
            name, ("MartyPC at 14.3 MHz" if turbo else "MartyPC") if marty else "86Box", disk, card, line, rec), flush=True)
        w.key("KeyO"); m.run(); M.guest_sleep(m, 3); m.pause()
        cals, tick = [w.sw("ffw_cal")], m.read(w.at("ffw_cball") + ON, 1)[0]
        if shots:
            from PIL import Image
            d = Path(shots)
            d.mkdir(parents=True, exist_ok=True)
            fw, fh, px = m.fbuf()
            im = Image.frombytes("RGB", (fw, fh), bytes(px))
            im.save(d / ("auto-%s-full.png" % name))
            wn = ui.window("Floppy Flipper")
            sx, sy = fw / 640.0, fh / {"vga": 480.0, "cga": 200.0, "herc": 348.0}[card]
            if card == "herc":
                sx = fw / 720.0
            box = [int(v) for v in (max(0, wn.x - 4) * sx, max(0, wn.y - 4) * sy, min(fw, (wn.x + wn.w + 4) * sx), min(fh, (wn.y + wn.h + 4) * sy))]
            im.crop(box).save(d / ("auto-%s.png" % name))
            print("     the options' page: %s (the window at %d,%d %dx%d of a picture %dx%d)" % (
                d / ("auto-%s.png" % name), wn.x, wn.y, wn.w, wn.h, fw, fh))
        w.shut()
        for _ in range(runs - 1):                       # (a count of 0: the window runs its test again)
            got = w.box(0, rec)
            cals.append(w.sw("ffw_cal"))
            say("the test again: %d, and the box as it was" % cals[-1], got == tick, got)
            w.shut()
        cal = cals[0]
        timed = cal > 1
        print("     the window's test: %s%s" % (
            "%d counts" % cal if timed else "not run (a 286 and up)",
            "; all %d: %s (least %d, most %d)" % (len(cals), " ".join(map(str, cals)), min(cals), max(cals)) if runs > 1 else ""))
        want = int(cal <= line)
        say("the box, with nothing kept: %s BY THE MACHINE; the line says %s (%+.1f%% of the line)" % (
            "TICKED" if tick else "not ticked", "yes" if want else "no", 100.0 * (cal - line) / line), tick == want and not rec & (RATE2 | HALF), (tick, cal, line, rec))
        # the game
        if marty:
            w.launch()
        else:
            g.rebase(); g.start(); m.pause()
        s, k = m.read(g.eat("ffe_set"), 1)[0], g.word(g.eat("ffe_k") + A["FFK_HMAX"])
        hmax = {"vga": 0, "cga": 12, "herc": 13}[card]
        say("Play: the game at %s refresh (ffe_set %02x); steps up to %d halved%s" % (
            "EVERY" if s & RATE2 else "half", s, k, " (FFYO_QUICK)" if k == 0x7FFF else ""),
            bool(s & RATE2) == bool(tick) and k == (0x7FFF if cal <= quick else hmax), (s, k))
        m.run(); m.key("Enter"); M.guest_sleep(m, 4); m.pause()
        s2, attr = m.read(g.eat("ffe_set"), 1)[0], m.read(g.eat("ffe_attr"), 1)[0]
        say("a game begun (attract %d): at %s refresh" % (attr, "EVERY" if s2 & RATE2 else "half"), not attr and bool(s2 & RATE2) == bool(tick), (s2, attr))
        if shots:
            fw, fh, px = m.fbuf()
            Image.frombytes("RGB", (fw, fh), bytes(px)).save(d / ("auto-%s-game.png" % name))
        return not w.bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cards", nargs="*", default=["vga", "cga", "herc"])
    ap.add_argument("--machine", action="append", help="a bench: what this machine reads and does by itself (ffrate.py's name of it)")
    ap.add_argument("--disk", default="build/640k-360.img", help="--machine: the floppy the game is on (one that ships)")
    ap.add_argument("--runs", type=int, default=5, help="--machine: the window's test this many times")
    ap.add_argument("--turbo", action="store_true", help="--machine marty-CARD: MartyPC's own --turbo, an XT's crystal undivided (14.3 MHz)")
    ap.add_argument("--shots", metavar="DIR", help="--machine: the options' page, whole and cropped to the window, and the game, as PNGs here")
    a = ap.parse_args()
    ffhs.OUT.mkdir(parents=True, exist_ok=True)
    if a.machine:
        ok = True
        for name in a.machine:
            ok = reads(name, a.disk, a.runs, a.shots, a.turbo) and ok
        sys.exit(0 if ok else 1)
    ok = True
    for card in a.cards:
        ok = run(card) and ok
    sys.exit(0 if ok else 1)
