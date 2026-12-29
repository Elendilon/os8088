#!/usr/bin/env python3
"""EIGHT WAYS' ATTRACT and its HELP PAGES (FLIPPER-SPEC 120.13, 120.14), as ffs4.py has ESCAPEMENT's.

    python3 tests/flipper/ffo4.py [vga|cga|herc ...]           # attract, against surf/oshow.py's groups and pages
    python3 tests/flipper/ffo4.py [cards] --first              # the first key pressed is seen (ffe10.py's: 98.1)
    python3 tests/flipper/ffo4.py [cards] --pages              # the help pages, against sim/ffhelp.py's own drawing
    ... --break lamp | leg                                     # one thing wrong on purpose, to see it fail

ATTRACT, on the shipped engine, stopped at the end of every image from the launch's first: the view, the turn of the pages and every group's step are the rule's to the image; each leg he
has a fin more, begun as the view comes to rest at an end and nowhere else, and with all eight the light is HANG EIGHT's; each lamp's byte is its group's, and every one is seen both lit and
dark; the words are their page's a second after a turn; the table's own song plays, as it is heard from below; the glass is the state's picture; a wave comes in and goes; a pause holds it;
Enter leaves for the ball, whose view has the whole of the blimp's display, and the game has nothing of it; a game that ends has attract back by itself.

THE PAGES: from a game at the top of the table, one at its foot, one between and attract: every page round, on the glass and in the card's memory, is ffhelp.py's drawing over the table as the
card holds it, in its own end's colours; then the claims, the module, the memory and the engine are what they were, and the images that follow are right.

FF_NOBUILD=1: build/ (build/fftest for --pages) is there already.
"""
import argparse
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PAGES = "--pages" in sys.argv
os.environ.setdefault("FF_TESTDIR", str(ROOT / ("build/fftest" if PAGES else "build")))
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "flipper")]
import ffs4                # noqa: E402  (it describes ESCAPEMENT)
import ffo1c               # noqa: E402  (...a CGA's and a Hercules's)
import ffo1                # noqa: E402  (...and this describes ours, over it)
import ffo2                # noqa: E402
import ffe1                # noqa: E402
import ffe10               # noqa: E402
import ffe11               # noqa: E402
import ffsurf              # noqa: E402
import ffsurfshow as SH    # noqa: E402
import ffdmd               # noqa: E402
import ffpages             # noqa: E402

T, A, N = ffo1.T, ffsurf.A, SH.N


def Game(ui, card):
    return (ffo1 if card == "vga" else ffo1c).Game(ui, card)


def Picture(card):
    return (ffo1 if card == "vga" else ffo1c).Picture(card)
LEGS = 7
o = ffo2.OSIM
np = ffe11.np


class Rule(ffe10.Rule):
    """The pan, the beat and the pages are ../sim/ATTRACT.md's; the height, the groups and the legs are this table's."""

    def __init__(self, card):
        super().__init__(card)
        s = SH.module("oshow", "oshow.py")
        self.bottom = struct.unpack_from("<H", T.desc_chunk(card), A["FFP_MAXLINE"])[0]
        self.groups, self.pages = s.groups(), [dict(when="", name=n) for n in s.ATTRACT]

    def enter(self, cam, lit):
        super().enter(cam, lit)
        self.leg, self.end = 0, cam in (self.top, self.bottom)       # (it is asked in the image attract begins in: a view that begins a line from an end comes to it in the next)

    def image(self):
        super().image()
        end = self.cam in (self.top, self.bottom)
        if end and not self.end:
            self.leg = (self.leg + 1) % LEGS
        self.end = end


class Show(ffs4.Show):
    def __init__(self, g, card):
        super().__init__(g, card)
        self.pic, self.blob = Picture(card), SH.pages_blob()

    def words(self, page):
        val = {"BALLS": 3, "HIGH": "0"}
        name = {v: k for k, v in SH.PAGE_VALUES.items()}
        return [ffdmd.pack([v for r in ffpages.draw(self.blob, SH.PAGE_ORDER.index(page), lambda c: val[name[c]], lit) for v in r]) for lit in (True, False)]

    def run(self, R, images, name):
        g, m, card = self.g, self.m, self.card
        R.enter(self.word("ffe_cam"), [None] * N["FFOL_N"])
        st, seen, legs, turned, was, glass, wrong, waves = None, {}, [], 0, None, 0, 0, set()
        refp = g.word(g.eat("ffe_k") + A["FFK_REFP"])
        for i in range(1, images + 1):
            t0 = self.word("ffs_t")
            ffe10.step(g)
            obs, leg0 = self.pic.observed(m) if i % 3 == 0 else None, R.leg
            R.image()
            if not self.byte("ffe_attr") or self.word("ffa_at") != R.a:
                self.fail(i, "%s: attract's clock is %d (running %d), the rule's %d" % (name, self.word("ffa_at"), self.byte("ffe_attr"), R.a))
                break
            s = g.state()
            self.pic.note(s)
            cam = self.word("ffe_cam")
            if cam != R.cam:
                self.fail(i, "the view is at line %d, the rule's %d" % (cam, R.cam))
            if not self.byte("ffe_hide") or self.word("ffs_state") != A["FFST_WAIT"]:
                self.fail(i, "a ball is drawn, or the model is in state %d" % self.word("ffs_state"))
            if R.leg != leg0 or i == 1:
                legs.append((R.leg, cam))
            # (the table's own part is done at the frame's end, behind this stop: it is the last image's)
            leg = leg0 if i > 1 else 0
            got = self.byte("ffoq_leg"), self.word("ffs_got"), self.byte("fin_on"), self.word("ffs_hang_t") != 0
            want = leg, (1 << leg) - 1, 3 | ((1 << leg) - 1) << 2, leg == LEGS - 1
            if got != want:
                self.fail(i, "the leg, his fins, the flippers there and the light are %s; the rule's %s" % (got, want))
            if i > 2 and (self.word("ffs_t") - t0) & 0xFFFF != 4:
                self.fail(i, "the clock goes on by %d" % (self.word("ffs_t") - t0))
            waves.add(self.word("ffs_wave") > 0)
            lit, gs = m.read(g.eat("ffoq_lit"), N["FFOL_N"]), m.read(g.eat("ffa_gs"), A["FFA_MAXG"])
            for k, gr in enumerate(R.groups):
                if gs[k] != (R.a + gr["phase"]) // gr["period"] % len(gr["steps"]):
                    self.fail(i, "group %s is at step %d" % (gr["name"], gs[k]))
                for x in gr["lamps"]:
                    seen.setdefault(x, set()).add(lit[x])
                    if R.lit[x] is not None and lit[x] != R.lit[x]:
                        self.fail(i, "lamp %d is %d, the rule's %d" % (x, lit[x], R.lit[x]))
            pg = R.words(0)[0]
            turned, was = (turned + 1 if pg == was else 0), pg
            page = SH.PAGE_ORDER[self.byte("ffow_pg")]
            want = {"high": "atitle"}.get(R.pages[pg]["name"], R.pages[pg]["name"])           # (no game was played: no best)
            if turned > 2 and page != want:
                self.fail(i, "page %s, the rule's %s" % (page, want))
            if turned >= self.fps and turned % 5 == 0:
                a, b = self.words(want)
                on = m.read(g.vat("ffv_dbss"), 384)
                if any(on[r:r + 16] not in (a[r:r + 16], b[r:r + 16]) for r in range(0, 384, 16)):
                    self.fail(i, "a second after the turn the text layer is not the page %s" % want)
            if i > 60 and self.byte("ffe_fit") != 1:
                self.fail(i, "the song is not in the sea's dress")
            self.late += s["per"] > refp * 5 // 2 and i > 3
            if obs is not None and st:
                if card == "herc" and self.pic.yoff is None:
                    self.pic.wrong(obs, self.pic.expect(st))
                self.pic.slow = 28                 # (a colour that is owed stands in its old picture, whole: ffo1.py says how long)
                w, q, _ = min(self.pic.judge(obs, s), self.pic.judge(obs, st), key=lambda v: v[0])
                if w and card != "vga":
                    w = ffs4.ffs1.boxes(self.pic, obs, st, s)
                for v in (s, st) if w and card == "vga" else ():       # (one of the cast who is changing, a piece as it was and a piece as it is)
                    masks = [self.pic.judge(obs, dict(v, cast=u["cast"], maybe=True)) and self.pic.bad for u in (st, s)]
                    if not (masks[0] & masks[1]).any():
                        w = 0
                        break
                glass += 1
                if w:
                    wrong += 1
                    if wrong <= 2:
                        g.shot("o4-%s-wrong%d.png" % (card, wrong))
                        self.fail(i, "the glass is not the picture: %d pixels (%d the other end's), %s" % (w, q, self.pic.where))
            if i % 60 == 0 and i <= 480:
                g.shot("o4-attract-%s-%d.png" % (card, i // 60))
            st = s
        if images > 400:
            dark = [x for x in range(N["FFOL_N"]) if seen.get(x) != {0, 1}]
            if dark or waves != {True, False}:
                self.fail(images, "lamps never both lit and dark: %s; a wave there and not: %s" % (dark, waves))
        print("  %s: %d images; legs begun %s; %d images' glass read, %d wrong; late %d" % (name, images, ", ".join("%d at line %d" % v for v in legs), glass, wrong, self.late))


def attract(card, broken=None):
    with ffo2.boot(card, ffe1.B / (ffe1.WAYS[card] + "360.img")) as ui:
        ffe1.Game = Game
        g = ffe10.launch(ui, card)
        m = g.m
        m.write(g.eat("ffe_set"), bytes([m.read(g.eat("ffe_set"), 1)[0] & ~A["FFS_FINE"]]))      # (judged without the fine scroll: ffe1.py)
        print("==== %s: EIGHT WAYS' attract against surf/oshow.py (the shipped engine)" % card)
        w, R = Show(g, card), Rule(card)
        if not w.byte("ffe_attr"):
            w.fail(0, "the game does not open in attract")
        ffe10.song(w, "at the launch, before the first frame")
        if broken == "lamp":                       # a group's lamps by one
            m.write(g.eat("ffoq_n"), bytes([5]))
            a = g.eat("ffoq_lamp")
            m.write(a, b"\xC3")
        elif broken == "leg":                      # a leg's fins, one too few
            a = g.eat("ffoq_look")
            m.write(a + m.read(a, 40).index(b"\xD3\xE0") + 2, b"\x90")
        end = g.eat("..@ffe_t_end")
        m.bp_exec(end)
        leg = R.bottom // R.speed + R.hold
        w.run(R, LEGS * leg + 40 if card == "vga" else 3 * leg, "from the launch")
        keep = lambda: [w.word(n) for n in ("ffa_at", "ffe_cam", "ffs_t", "ffs_wave", "ffa_pgc")]          # noqa: E731

        def tap(key, n=8):
            m.key(key, down=True, up=False)
            for _ in range(4):
                ffe10.step(g)
            m.key(key, down=False, up=True)
            for _ in range(n):
                ffe10.step(g)
        tap("KeyP")
        a = keep()
        for _ in range(20):
            ffe10.step(g)
        if keep() != a:
            w.fail(0, "attract moves under a pause")
        tap("KeyP")
        if keep()[0] == a[0]:
            w.fail(0, "attract does not go on after the pause")
        # --- a game
        m.key("Enter", down=True, up=False)
        k = 0
        while w.byte("ffe_attr") and k < 200:
            ffe10.step(g)
            k += 1
        m.key("Enter", down=False, up=True)
        for _ in range(3):
            ffe10.step(g)
        S = ffsurf.sim(card)
        fields = ("got", "gulls", "hang_t", "sun_t", "score", "ball", "state", "blows", "whale", "pot", "fed", "clip", "extra", "rides")
        got = {n: struct.unpack("<" + ("3H" if n == "blows" else "I" if n == "score" else "H"), m.read(g.eat("ffs_" + n), 6 if n == "blows" else 4 if n == "score" else 2)) for n in fields}
        off = {n: v for n, v in got.items() if list(v) != (getattr(S, n) if n == "blows" else [getattr(S, n)])}
        if k >= 200 or off or w.byte("fin_on") != 3 or w.word("ffs_wave") or any(m.read(g.eat("ffoq_lit"), N["FFOL_N"])) or w.byte("ffoq_on"):
            w.fail(0, "the game begun from attract has something of it: %d images, %s" % (k, off))
        for _ in range(12):
            ffe10.step(g)
        d = T.card_desc(card)
        if w.word("ffe_cam") > d["disp"][0][1] - d["art"]:
            w.fail(0, "the ball waits and the blimp's display is cut: the view is at %d" % w.word("ffe_cam"))
        print("  Enter: the game began %d images on; its state is a new game's, and the blimp's display is whole over the ball" % k)
        # --- its end: five seconds, and attract by itself
        m.write(g.eat("ffn_done"), b"\1"); m.write(g.eat("ffs_clip"), b"\0\0"); m.write(g.eat("ffs_state"), struct.pack("<H", A["FFST_OVER"]))
        k = 0
        while not w.byte("ffe_attr") and k < 2 * R.over + 200:
            ffe10.step(g)
            k += 1
        if not w.byte("ffe_attr") or abs(k - R.over) > 4:
            w.fail(0, "attract after a game: %d images, the rule's %d" % (k, R.over))
        w.run(R, 40, "after the game")
        print("  the game over: attract again after %d images" % k)
        ffe10.anykey(w, home=S.FL[0]["home"])
        m.bp_exec()
        m.key("Escape")
        m.run()
    for b in w.bad:
        print("  WRONG  " + b)
    if w.late > 3 * leg // 100:
        print("  WRONG  %d late frames" % w.late)
    print("  %s: %s" % (card, "attract holds to the rule" if not w.bad else "%d THINGS WRONG" % len(w.bad)))
    return not w.bad and w.late <= 3 * leg // 100


class Help(ffs4.Help):
    NAME, SHOW, DESIGN, PICTURE = "ways", SH, "ohelp", staticmethod(Picture)
    FILE = property(lambda self: ffe1.WAYS[self.card] + "/EIGHTWAY.FFT")

    def heap(self):
        """...but for the window's part, which help may give up for its own claim (ff_dropshell: the cast's is not lent before that)."""
        g = self.g
        if g.word(g.at("ff_wds")):
            self.shell = g.word(g.at("ff_wds"))
        return [c for c in super().heap() if struct.unpack_from("<H", c)[0] != getattr(self, "shell", 0)]


def pages(card):
    with ffo2.boot(card) as ui:
        g = Game(ui, card)
        g.start()
        m, h = g.m, Help(g)
        end, seen, bad = g.eat("..@ffe_t_end"), 0, 0

        def images(n):
            m.bp_exec(end)
            for _ in range(n):
                m.run()
                assert m.wait_stop(60) == "breakpoint"

        def still(x, y):                           # a ball held somewhere
            m.pause()
            m.write(g.eat("ffs_x"), struct.pack("<iihh", x * 256, y * 307, 0, 0)), m.write(g.eat("ffo_easy"), bytes(4))
            for n, v in (("state", A["FFST_HOLD"]), ("hold", A["FFOH_SHUT"]), ("clip", 0), ("timer", 30000)):
                m.write(g.eat("ffs_" + n), struct.pack("<H", v))
            images(60)

        def attr():
            m.write(g.eat("ffn_done"), b"\1"); m.write(g.eat("ffs_state"), struct.pack("<H", A["FFST_OVER"])); m.write(g.eat("ffa_auto"), b"\1")
            m.write(g.eat("ffa_over"), struct.pack("<H", 1000)); m.write(g.eat("ffe_clip"), b"\xff")
            images(40)
            assert m.read(g.eat("ffe_attr"), 1)[0], "attract did not begin"
        for name, prep in (("a ball at the top", lambda: still(160, 60)), ("a ball at the foot", lambda: still(160, 560)), ("the view between the ends", lambda: still(160, 330)), ("attract", attr)):
            prep()
            h.tag, wrong = name, len(h.bad)
            h.to("..@ff_t_frame")
            s = dict(eng=m.read(g.ebase, g.e["ffe_end"]), mod=m.read(g.vbase, g.v["ffv_end"]), heap=h.heap(), st=g.state())
            h.pic.note(s["st"])
            if card == "vga":
                s["vram"] = h.vram()
            else:
                s["table"], s["stale"] = h.table(), 1
            m.bp_exec()
            m.key("KeyH", down=True, up=False)
            h.to(ffe11.HWAIT)
            h.release("KeyH")
            n, at = len(h.d["pages"]), m.read(g.at("ff_hpage"), 1)[0]
            for k in range(n):
                h.to(ffe11.HWAIT)
                h.page((at + k) % n)
                h.turn("ArrowRight" if k % 2 else "KeyM")
            h.turn("ArrowLeft")
            h.to(ffe11.HWAIT)
            h.page((at + n - 1) % n)
            m.key("KeyH", down=True, up=False)
            h.to("..@ff_t_frame")
            cov, g.v["ffv_cov"] = g.v["ffv_cov"], g.v["ffv_end"]      # (this table has no cover: its map is never read, and is help's leavings)
            (ffs4.same if card == "vga" else h.same)(*((h, s) if card == "vga" else (s,)), "%s, after help" % name)
            g.v["ffv_cov"] = cov
            m.bp_exec()
            m.key("KeyH", down=False, up=True)
            m.pause()
            images(2)                              # (help puts the table on the glass, and the next image the ball)
            h.pic.slow = 28
            r = ffo1.ffs1.follow(g, h.pic, 40)
            seen, bad = seen + r[0], bad + r[1]
            print("     %s, %s: %s" % (card, name, "ok" if len(h.bad) == wrong and not r[1] else "WRONG"))
        print("==== %s: EIGHT WAYS' help: %d pages and round from 4 states, %s; %d looks after it, %d wrong" % (
            card, n, "all the reference's, each in its end's colours, and all as it was" if not h.bad else "%d WRONG" % len(h.bad), seen, bad))
        for b in h.bad[:12]:
            print("  WRONG  " + b)
    return not h.bad and not bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cards", nargs="*", default=["vga", "cga", "herc"])
    ap.add_argument("--pages", action="store_true")
    ap.add_argument("--first", action="store_true")
    ap.add_argument("--break", dest="broken", choices=("lamp", "leg"))
    a_ = ap.parse_args()
    ffo2.build()
    if a_.first:
        ffe1.Game = Game
        sys.exit(0 if all([ffe10.first(c, None, lambda q: ffo2.boot(q, ffe1.B / (ffe1.WAYS[q] + "360.img"))) for c in a_.cards]) else 1)
    sys.exit(0 if all([pages(c) if a_.pages else attract(c, a_.broken) for c in a_.cards]) else 1)
