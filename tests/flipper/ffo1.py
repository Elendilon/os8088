#!/usr/bin/env python3
"""EIGHT WAYS on the glass (FLIPPER-SPEC 120.8): every finished frame of a run against the table's picture, the eight
flippers in their poses and the ball, ALL COLOURS JUDGED on the VGA - each entry the colour its own end of the
table has there, each run whole in the picture the state says, or - what the module turns by its clock - in any of its own.

    python3 tests/flipper/ffo1.py [vga|cga|herc ...] [--images N]
    python3 tests/flipper/ffo1.py vga --look          # pictures of a game as it is played, and no judging
    ... --break shape | wave | turn                   # one thing wrong on purpose, to see it fail: a band of the clean copies moved; a
                                                      # wave taken to be 1.2 s on; the coming pair's runs not written

It is played by a script's keys, and what a script would seldom meet is staged: all eight flippers there, the ball sent the length
of the table and back at three speeds, a wave of each size, HANG EIGHT's light and the deep's. FF_NOBUILD=1: build/fftest/eight360.img is there.
"""
import argparse
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).resolve().parent)]
os.environ.setdefault("OS88_BOOTCACHE", "0")
os.environ.setdefault("FF_TESTDIR", str(ROOT / "build/fftest"))
import ffs1                # noqa: E402  (how a glass is judged; it describes ESCAPEMENT)
import ffo2                # noqa: E402  (...and this describes ours, over it)
import ffe1                # noqa: E402
import ffsurf              # noqa: E402

M, T, A = ffo2.M, ffsurf.describe(), ffsurf.A
T.use(card_desc=ffs1.ffesc._CARD_DESC)
FIELDS = ffo2.OSIM.FIELDS


class Game(ffo2.Game):
    def state(self):
        st = super().state()
        if self.card != "vga":                     # (a box that is due goes when there is time: what the GLASS has of each)
            st["pose"] = tuple(self.m.read(self.vat("ffv_gp"), ffsurf.NFL))
        st["on"] = self.m.read(self.eat("fin_on"), 1)[0]
        if self.card == "vga":                     # (what the module shows, which may not be what was asked)
            st["ask"], st["cam"] = st["cam"], self.word(self.vat("ffv_cur"))
            st["left"], st["cur"] = self.m.read(self.vat("ffv_zleft"), 1)[0], self.m.read(self.vat("ffv_zcur"), 1)[0]
            b = self.m.read(self.eat("ffo_pl"), A["FFPL_ZSIZE"])
            st["show"] = b[0], bytes(b[A["FFPL_FR"]:A["FFPL_ON"]]), bytes(b[A["FFPL_ON"]:A["FFPL_WHITE"] + 2])
        return st


class Picture(ffs1.Picture):
    CGA16 = ffs1.Picture.CGA16
    MOODS = [c["colours"] for c in ffsurf.cards()[0]["cga_sets"]]

    def colours(self, show):
        """What the 256 entries are at each end, told `show`; and the runs that turn by the clock, any frame of which will do."""
        if show in self.sets:
            return self.sets[show]
        np, a = self.np, ffsurf.art_()
        six = lambda b: np.frombuffer(bytes(v >> 2 for v in b), np.uint8).reshape(-1, 3)      # noqa: E731
        look, frames, lamps = ffsurf.LOOKS[show[0]], show[1], show[2]
        art, rec = six(ffsurf.look_art(look)), ffsurf.runs_by_name()
        base = six(a["pal"].tobytes()).copy()
        base[:64] = art[:64]
        ends = {"top": base, "low": base.copy()}
        ends["low"][48:64] = art[64:]

        def put(n, c):
            r = rec[n]
            for z in ("top", "low"):
                if r["zone"] in (None, z):
                    ends[z][r["start"]:r["start"] + r["n"]] = c
        for k, n in enumerate(ffsurf.STATERUNS):
            own, waves = ffsurf.frames(n, look), a["waves"]
            past = frames[k] - (len(ffsurf.LOOKS[:3]) - show[0]) * len(own)       # (into the waves' pictures, which stand behind the last look's round)
            put(n, six(own[frames[k]] if frames[k] < len(own) else (waves["small"][n] + waves["big"][n])[past]))
        for k, n in enumerate(ffsurf.LAMPRUNS):
            on, off = six(rec[n]["on"]), six(rec[n]["off"])
            put(n, np.array([on[i] if lamps[k] >> i & 1 else off[i] for i in range(rec[n]["n"])], np.uint8))
        turn = [(rec[n]["start"], rec[n]["n"], rec[n]["zone"], [six(f) for f in ffsurf.frames(n, look)]) for n in ffsurf.CYCLERUNS]
        turn.append((64, 16, None, [np.frombuffer(T.ball_palette(), np.uint8).reshape(16, 3)] + [six(f) for f in ffsurf.flare()[0]]))
        self.sets[show] = ends, turn
        return self.sets[show]


def poke(g, **words):
    for n, v in words.items():
        g.m.write(g.eat(n), struct.pack("<H", v & 0xFFFF))


FULL = 1400
LAGS = (9, 14, 20, 28)                              # images a colour may be owed for, tried in turn
LATEST = LAGS[-1]
GLIDE = 80                                          # every so many images the ball is sent the length of the table and back...
SPEEDS = (8, 14, 24)                                # ...so many lines an image


class Stage:
    """What the run has staged for it, by the image."""

    def __init__(self, g):
        self.g, self.down = g, 0

    def act(self, i):
        g, m = self.g, self.g.m
        k = (1 if i // 9 % 3 == 0 else 0) | (2 if (i + 4) // 11 % 3 == 1 else 0)
        for bit, name in ((1, "ShiftLeft"), (2, "ShiftRight")):
            if (k ^ self.down) & bit:
                m.key(name, down=bool(k & bit), up=not k & bit)
        self.down = k
        if i == 160:                                # every flipper is there
            m.write(g.eat("fin_on"), b"\xff")
            m.write(g.eat("fin_new"), b"\xff")
            poke(g, ffs_got=63)
        if i % 150 == 40:                           # a wave, small and big by turns
            poke(g, ffs_wave=1, ffs_wavef=(i // 150 & 1) * A["FFOW_BIG"] | A["FFOW_RIGHT"], ffs_set_t=600)
        if i in (520, 1040):                        # HANG EIGHT's light, and back
            poke(g, ffs_hang_t=9000 if i == 520 else 1)
        n, j = divmod(i, GLIDE)
        v = SPEEDS[n // 2 % 3]
        if (n % 4 > 1 or n == 1) and j * v <= 540:  # (the first time with six of them not there yet)
            y = 30 + j * v if n & 1 else 570 - j * v
            m.write(g.eat("ffs_x"), struct.pack("<iihhHH", 160 * 256 if 340 > y > 60 else 118 * 256, y * 307, 0, (v if n & 1 else -v) * 307 // 4, 0, 0))
            m.write(g.eat("ffp_rkey"), struct.pack("<H", 0xFFFE))
            poke(g, ffs_reg=0, ffs_hold=0, ffs_clip=0, ffs_air=900, ffs_wet=ffo2.OSIM.OSim.depth(ffsurf.sim("vga"), y * 307))
        elif i == 1250:                             # out of breath: the deep's light, till it has sunk
            poke(g, ffs_state=0, ffs_air=2, ffs_wet=2)
            m.write(g.eat("ffs_x"), struct.pack("<ii", 150 * 256, 400 * 307))


def run(card, images, broken=None):
    seen, looks, waves, had, ghosts, steady = set(), set(), set(), [], {}, []
    with ffo2.boot(card) as ui:
        g = Game(ui, card)
        print("==== %s\n  load: %.1f s from Enter to the first frame: %.1f in reads, %.1f unpacking, %d reads" % ((card,) + g.start()))
        m = g.m
        if broken == "turn":                       # (turn_image counts its runs and writes none: `call far` out of it)
            a = g.eat("turn_image")
            m.write(a + m.read(a, 160).index(b"\xFF\x1E"), b"\x90" * 4)
        if broken == "shape":                      # (each clean copy's bands from an address on; a small card's poses from a byte on)
            for i in range(ffsurf.NFL):
                rec = g.vat("ffv_fj") + A["FFJ_FLIP"] + i * A["FFJF_SIZE"]
                if card != "vga":
                    m.write(rec + A["FFJF_AT"], struct.pack("<H", g.word(rec + A["FFJF_AT"]) + 1))
                    continue
                for k in range(ffsurf.MOST):
                    at = g.vat("ffv_fj") + g.word(rec + A["FFJF_ROWS"]) + 2 * T.NPOSE + A["FFBD_B"] + k * A["FFBB_SIZE"] + A["FFBB_AT"]
                    m.write(at, struct.pack("<H", g.word(at) + 1))
        pic, stage = Picture(card), Stage(g)
        reads = g.state

        def state():
            """A FIN THAT IS NOT WON IS ON NOBODY'S ARM. (The poses are what the GLASS has, and it is judged by them: they do not say who should be there. Asked of what is read of the
            guest and of nothing else: the judging below tries poses of its own)"""
            st = reads()
            if not steady or steady[0] != st["on"]:
                steady[:] = [st["on"], st["frames"]]
            for k, f in enumerate(T.sprites(card)[:ffsurf.NFL]):
                if k >= ffsurf.OWN and st["frames"] - steady[1] > 8 and f["y"] < st["cam"] + pic.d["view"] and f["y"] + f["h"] > st["cam"]:
                    if (st["pose"][k] == ffsurf.AWAY) == bool(st["on"] >> k & 1):
                        ghosts.setdefault(f["name"], set()).add(st["frames"])
            return st
        g.state = state
        told = pic.note

        def note(st):
            if (st["frames"], st["pose"]) not in [(q["frames"], q["pose"]) for q in had[-12:]]:
                had.append(st)                     # (what the last images were, each once: judging tells of them again)
            v = st.get("show")
            if v:
                looks.add(v[0])
                n = len(ffsurf.frames("sea", "noon")) * (3 - v[0])
                if v[1][3] >= n:
                    waves.add(v[1][3] - n)
                if broken == "wave" and n <= v[1][3] < n + 60:      # (...the sea taken to be twelve pictures on: 1.2 s)
                    st = dict(st, show=(v[0], v[1][:3] + bytes([v[1][3] + 12]) + v[1][4:], v[2]))
            for f, p in zip(T.sprites(card), st["pose"]):
                if f["y"] < st["cam"] + pic.d["view"] and f["y"] + f["h"] > st["cam"]:
                    seen.add((f["name"], p))
            told(st)
        pic.note = note
        judge, late = pic.judge, {}

        def judged(obs, st):
            """A colour that is owed is right in its old picture, whole, until its window has room (FLIPPER-SPEC 111.3): how many images that
            is, is found and said. (While the ball's box is at the view's top the box goes first.)"""
            if card != "vga":
                note(st)
                return judge(obs, st)
            note(st)
            told_ = {k: v for k, v in pic.told.items() if st["frames"] - v < LATEST + 8}
            for n in LAGS:
                pic.slow, pic.told = n, dict(told_)
                r = judge(obs, st)
                if not r[0]:
                    break
            pic.told = told_
            if not r[0]:
                late[st["frames"]] = min(n, late.get(st["frames"], 99))
            return r
        pic.judge = judged
        either, behind, beam = pic.either, [], []

        def straddles(obs, v):
            """A RING CARD writes an image's boxes after its sync, and when a stroke moves every flipper in the view (or the image ran long, [ffe_long]) the beam
            is at the last of them first: one refresh with a box as the image before had it. -> the pixels of view v that are in none of what the
            last images had there, each flipper and the ball (ffs1.boxes, for more than one box and more than two poses)."""
            off = None
            for p in had[-4:]:                     # (no two flippers' boxes meet: a pixel is one's)
                for q in had[-4:]:
                    o, e = pic.undisplay(obs.copy(), pic.expect(dict(v, pose=p["pose"], **{k: q[k] for k in ("bx", "by", "bfr", "hide")})), v["cam"])
                    y, x = (pic.yoff if card == "herc" else None) or (0, 0)
                    w = o[y:y + e.shape[0], x:x + e.shape[1]] != e
                    off = w if off is None else off & w
            return int(off.sum())

        def whole(obs, st, older):
            r = either(obs, st, older)
            if card != "vga":
                for v in had[-3:] if r[0] and (any(q["long"] for q in had[-4:]) or len({tuple(q["pose"]) for q in had[-4:]}) > 1) else ():
                    if not straddles(obs, v):
                        beam.append(r[0])
                        return 0, 0
            if r[0] and card == "vga":
                for v in (older, st):              # A VIEW THAT GAVE WAY (111.2: the colours were not in yet) shows lines the engine did not ask for: a fin
                    if v and v["ask"] != v["cam"]:  # in them stands as the glass last had it, whole, and is told with the view it was asked in, an image later
                        v, best = dict(v, pose=list(v["pose"])), r[0]
                        for k, f in enumerate(T.sprites(card)):
                            if v["cam"] - f["h"] < f["y"] < v["cam"] + 200:
                                best, v["pose"][k] = min((judged(obs, dict(v, pose=v["pose"][:k] + [p] + v["pose"][k + 1:]))[0], p) for p in range(len(f["data"])))
                        if not best:
                            behind.append(r[0])
                            return 0, 0
            return r
        pic.either = whole
        r = ffs1.follow(g, pic, images, stage.act)
        print("  %d finished frames judged, %d wrong (%d pixels the other end's); views held %d; late %d of %d" % (r + (images,)))
        if beam:
            print("  (%d refreshes with a stroke's boxes going by the beam: every pixel as one of the last images had it)" % len(beam))
            assert len(beam) * 100 <= r[0], "too many of those"
        if behind:
            print("  (%d refreshes where the view gave way to its colours and a fin in it stood, whole, as it was left)" % len(behind))
        if card == "vga":
            v = list(late.values())
            print("  every colour is one told in the last %d images in %d of them, %d in %d, %d in %d, %d in %d" % sum(((n, v.count(n)) for n in LAGS), ()))
        want = {(n, k) for i, (n, p) in enumerate(ffsurf.FINS) for k in range(len(p) + (i >= ffsurf.OWN))}
        print("  %d of the %d poses were in a view (not: %s); the looks %s; %d of a wave's 72 pictures of the sea" % (
            len(want & seen), len(want), sorted(want - seen), sorted(looks), len(waves)))
        if ghosts:
            print("  A FIN IS THERE AND IS NOT WON, or is won and is not there: %s" % {k: "%d images" % len(v) for k, v in ghosts.items()})
        m.pause()
        g.shot("o1-%s.png" % card)
        m.run(); m.key("Escape"); m.advance(frames=60)
    if images >= FULL and not broken:
        # (the picture in the middle of his own two's stroke, on a small card: an image has four steps there, and may go past it)
        assert not want - seen - ({(n, 3) for n, _ in ffsurf.FINS[:ffsurf.OWN]} if card != "vga" else set()), "the run did not show every pose"
        assert card != "vga" or looks >= {0, 1, 2} and len(waves) >= 60, "the run did not show every light, or the waves"
    return r[0] > images and not r[1] and not ghosts


def look(card):
    """Pictures of a game as it is: the wait, the throw, the fall, the surface; and a few seconds of the script's play."""
    with ffo2.boot(card) as ui:
        g = Game(ui, card)
        g.start()
        m = g.m
        m.run()
        m.advance(frames=60)
        g.shot("o1-%s-look0.png" % card)
        m.key("ShiftLeft", down=True)
        m.advance(frames=36)
        m.key("ShiftLeft", up=True)
        for i in range(1, 13):
            m.advance(frames=24)
            if i % 3 == 0:
                m.key("ShiftLeft", down=True)
                m.advance(frames=6)
                g.shot("o1-%s-look%d.png" % (card, i))
                m.key("ShiftLeft", up=True)
            else:
                g.shot("o1-%s-look%d.png" % (card, i))
            print(i, {k: v for k, v in g.state().items() if k in ("cam", "bx", "by", "miss", "frames")}, "state", g.word(g.eat("ffs_state")))
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("cards", nargs="*", default=["vga"])
    ap.add_argument("--images", type=int, default=FULL)
    ap.add_argument("--look", action="store_true")
    ap.add_argument("--break", dest="broken", choices=("shape", "wave", "turn"))
    a = ap.parse_args()
    ffo2.build()
    ok = True
    for c in a.cards:
        ok &= look(c) if a.look else run(c, a.images, a.broken)
    print("ok" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
